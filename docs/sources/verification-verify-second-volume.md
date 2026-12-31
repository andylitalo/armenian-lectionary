# Verification: saint days served from the Second Volume

Branch `verify/second-volume`. Scope: the `second-volume-cycle` tier
(`armenian_lectionary/data/second_volume_cycles.json`, `_tier_cycle_saint`) and the winter
`generative-saint` days, over 2001–2532. Source: the book-wide transcription of the
Տօնացոյց (grabar-ocr, 2026-12-04), pp.555–639 for the Second Volume and pp.460–548 for the
canons. Line ids are `pNNN.LLL`. "Image checked" means the line's crop was opened and read;
anything else was read from the transcription only. The case-by-case record, with every
quoted line, is `review-cases-verify-second-volume.json`.

## 1. What was wrong and what changed

The artifact on `main` was derived from an English translation of an older OCR and then
filtered against the sacredtradition.am cache. Where the cache had a year of the type it was
right. Where it had none, it was often not: of the tier's 1,543 days in 2001–2532, 461 named
a different saint from the printed line and 22 more had the right saint under an incomplete
name. All 483 are in year-types with no cached year, except 2008-07-24 and 2008-07-28 (names
only; the site agrees with the print).

The artifact was replaced, not patched, because the errors were not scattered: whole
year-types were laid out by the wrong section or by no leap rule.

- `docs/sources/second_volume_laydown.tsv` (new) is the digitization: one row per printed
  day that names a canon of the movable saint pools, in each of the 36 sections, with the
  line ids it was read from, 533 rows at the time. It is hand-maintained.
- `dev/build_cycles_from_laydown.py` (new) lays those rows onto year-types and writes the
  artifact. It reads nothing else. `dev/build_second_volume_cycles.py` and
  `dev/saint_schedule.py` were not run; the first was marked superseded and has since
  been removed.
- Each artifact record gained a third element, the canons the line names in order, and the
  served name is built from it. The engine's one-pair companion override
  (`_TR_SAINT_COMPANION_OVERRIDES`) is removed: the data now says it.
- No date-keyed patch was added.

## 2. How a year-type reads the Second Volume

A civil year uses the section whose printed Easter month-day equals the year's Gregorian
Easter. `dev/second_volume_index.py validate` (since removed: it read the old OCR's English
translation) reported 0 mismatches between the 36 section headings and
`second_volume_index.csv`; the 320 cached days the tier serves agree with the
printed rows of the section chosen this way.

**Leap years** carry two letters. The first serves January and February, the last serves
March onward. Printed for Ք, the leap-only 36th section (p639.042–046, image checked):
«Աստի յառաջ տես ՚ի Փ տարեգիրն, զի Ք տարեգիրն միայն ՚ի նահանջ տարին լինի, և մինչեւ ՚ի
վերջ փետրուարի ՚ի գործ ածի» ("From here on see year-letter Փ, for year-letter Ք occurs
only in a leap year and is used until the end of February"). The leap notes say the same
of each pair ("kept under the first letter Թ after the Nativity", p574.008–009). So a leap
year with Easter X reads January–February from the section of X+1 day and the rest from
section X. sacredtradition.am 2004 (Easter April 11, pair ՆՅ) and 2016 January agree. No
year in 2001–2532 has Easter April 25 in a leap year, so section Ք is not used in range.

**Leap notes.** Nine sections carry a note in small type naming the pair it binds. The
preface (Third, p555.057–073, image checked) limits each note to its pair: «Զայս խրատս
միայն ՚ի նոյն տարին պարտիս պահել՝ որ իցէ նահանջ, եւ գիր տարւոյ ԺԹ» ("keep this instruction
only in the year that is a leap year with year-letter ԺԹ"). The notes, all read on the
images: Ը p574.004–015 (ԹԸ), Թ p576.019–029 (ԺԹ), Ի p580.039–050 (ԼԻ), Խ p584.055–066 (ԾԽ),
Ձ p593.044–056 (ՂՁ), Ն p603.051–063 (ՆՅ; image not reopened in the final pass), Չ
p610.034–051 (ՉՈ), Ս p619.036–047 (ՍՌ), Ր p627.034–054 (ՐՏ). Each is a row with parity
`leap` in the laydown. Five leap rows are inferences from a note, not its words, and are
marked `inferred` in the laydown (for example ԾԽ: Vahan moves to Monday with Gordius, so
Tuesday keeps Eugenia alone).

**Cross-references.** Seven sections print "see letter X" for part of the year, with the
date shift stated or implied by the weekday grid: Բ from Ա, +1 (p561.002–006); Գ from Ա, +2
(p562.049–053); Մ from Ճ for January (p599.034–037); and the last week before Advent in Ծ
from Խ (p587.050–056), Յ from Մ (p602.046–052), Ռ from Զ (p618.037–043), Փ from Ւ
(p636.079–085). Those for Բ, Գ, Յ and Ռ were read on the images.

## 3. Readings: each pool saint against its First Volume canon

The day's readings are the first-named canon's. Engine citations were compared with the
printed canon (chapter, verses, incipit). "=" means identical; differences are recorded in
section 7, not changed.

| Canon | First Volume lines | Printed readings | Engine |
|---|---|---|---|
| Peter, Blaise, Absalom | p460.075–p461.002 | Wis 5.1–8; Bar 3.31–4.4; Rom 8.28–39; Jn 10.11–16 | = |
| Anton | p461.003–016 | Prov 21.16–24; Isa 19.19–21; Heb 11.32–40; Mt 10.37–42 | Prov 21.15–24 |
| Theodosius | p461.017–031 | Wis 6.2–10; Isa 45.1–2; 1 Tim 2.1–7; Lk 7.1–10 | Wis 6.1–9 |
| Cyricus and Julitta | p461.032–047 | Prov 14.1–6; Zech 8.4–5; Isa 60.8–9; Heb 2.14–18; Lk 9.44–48 | = |
| Vahan of Goghtn | p461.048–059 | Prov 7.1–7; Ezek 12.17–19; Rom 8.12–27; Lk 9.23–27 | = |
| Tryphon, Barsauma, Onuphrius | p461.060–070 | Isa 41.15–20; 2 Pet 2.9–15 (printed «ա. Պետրոս»); Jn 9.39–10.10 | = |
| Athanasius and Cyril | p461.071–083 | Prov 11.2–11; Isa 61.3–7; Heb 13.7–9; Jn 16.33–17.8 | = |
| Gordius, Polyeuctus, Grigoris | p461.084–093 | Wis 2.23–3.8; Isa 16.9–12; 2 Cor 5.1–5; Lk 21.12–19 | never heads a day; not served |
| Eugenia | p462.001–013 | Prov 1.20–25; Isa 55.10–13; Rom 15.30–33; Lk 12.32–40 | = |
| Gregory the Theologian | p462.014–027 | Prov 8.33–36; Hos 10.12; Amos 5.10–14; Acts 20.25–32; Jn 10.11–16 | **Acts 2.25–32** |
| Eugenius, Macarius | p462.028–037 | Zeph 3.19–20; 2 Cor 10.3–6; Mt 10.23–33 | = |
| Sahak the Parthian | p465.007–020 | Wis 7.12–18; Isa 61.3–7; Heb 13.17–21; Jn 10.11–16 | = |
| 150 Fathers | p465.088–p466.006 | Ezek 3.16–19 (printed «Դ. 16»); 2 Cor 6.1–14; Mt 12.22–32 | = |
| Thaddeus and Sandoukht | p517.016–034 | Wis 1.1–7; Jer 16.16–21; 1 Cor 12.28–13.10; Lk 9.1–6 | = |
| Cyprian | p517.052–063 | Isa 46.12–13; Gal 3.13–22; Lk 15.1–10 | = |
| Athenogenes | p517.064–076 | Prov 8.1–4; Mal 2.5–7; 1 Pet 5.1–7; Jn 16.33–17.8 | = |
| Forefathers | p517.084–p518.022 | Gen 4.1–50.26; Num 20.23–30; Deut 34.5–12; Josh 24.29–33 (printed «23»); 1 Kgdms 15.34–16.13; Heb 11.1–31; Lk 20.34–40 | selections; see 7 |
| Sons and Grandsons | p518.029–046 | Jer 17.7–8; Isa 61.3–7; 2 Tim 1.6–14; Lk 11.29–32 | = |
| Maccabees | p518.061–073 | Prov 29.2–7; 2 Macc 6.18–7.42; Heb 11.32–40; Mt 5.17–20 | = |
| Twelve Prophets | p518.074–p519.016 | twelve lessons; Rom 11.2–5; Lk 13.31–35 | five start verses differ; see 7 |
| Sophia | p519.024–034 | Prov 11.30–12.4; Hos 14.6–9; 2 Cor 4.6–14; Lk 12.2–10 | Hos 14.6–7 |
| 200 Fathers of Ephesus | p519.051–062 | Ezek 3.16–19; 2 Tim 1.6–14; Lk 10.16–20 | = |
| Andrew the general | p527.007–018 | Prov 4.10–27; Isa 48.17–21; 2 Cor 10.3–6; Mt 10.37–42 | = |
| Adrian | p527.019–029 | Lam 3.22–56; Rom 8.18–27; Jn 16.1–5 | Jn 16.1–4 |
| Abraham and Khoren | p547.090–p548.009 (referred from p527.037–041) | Wis 5.16–18; Lam 3.22–56; 2 Tim 3.10–15; Lk 12.32–40 | Wis 5.15–17 |

The lines carrying a differing citation, and p462.024 and p466.001, were read on the
images; the other canon lines were read from the transcription.

One real error: **Gregory the Theologian's Acts reading is chapter 20, not 2** (p462.024,
image checked: «Ի. 25. Եւ արդ ահաւասիկ. վ. 32. ընդ սուրբսն ամենայն»). The site prints
2.25–32 on all 18 cached days and the engine follows it. Not fixed here: the citation is in
the validated table, so the fix is a source correction and a table rebuild that makes the
engine differ from the cache on purpose. Needs the maintainer's decision.

## 4. Results by sub-class (days in 2001–2532)

| Sub-class | Days | Verdict |
|---|---|---|
| `second-volume-cycle`, unchanged | 1,060 | confirmed: printed row and canon agree with what was served |
| `second-volume-cycle`, name only | 22 | corrected: readings were right, a companion was missing or extra |
| `second-volume-cycle`, different saint | 461 | corrected: winter 117, summer 296, autumn 48 |
| winter `generative-saint` | 24 | 18 promoted unchanged (Jan 30, Easter April 11, common: p601.063; Jan 27, Easter April 23, leap: p633.004–005); 6 corrected (Easter April 23, leap: Feb 1, 3, 12) |
| summer `generative-saint` | 25 | now printed rows too: 19 unchanged, 6 corrected (Aug 3 Easter March 22, Aug 5 Easter March 24: Eugenius, not Tryphon) |
| February 13, Easter April 25 | 5 | was an unnamed estimate with no readings; now Thaddeus and Sandoukht (p636.015–016) with the Presentation-eve block, best-guess |

The tier now serves 1,592 days. Every one traces to a laydown row with line ids except the
12 days of the two rows discussed in section 6.1. All 62 year-types that occur in 2001–2532
(35 Easter dates; 28 of the types are leap) are covered. In the served range 2001–2027
nothing changes except the two 2008 names.

The summer `generative-saint` days are the summer branch's class. They move here because the
rows are printed and the artifact is this branch's; the tier itself was not touched. After
this change `_tier_generative_saint` wins on no date with the shipped data.

## 5. Every fix

Before → after for each corrected or promoted cell (a cell is one date in one year-type).
"+" marks a companion in the name. "cycle"/"gen" is the tier that served it before.

| Year-type | Date | Days | Before | After | Printed line | Kind |
|---|---|---|---|---|---|---|
| March 22, common | July 23 | 4 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Cyricus and His Mother Julitt | p558.049–050 | corrected |
| March 22, common | July 27 | 4 | St. Vahan of Goghtn + (cycle) | St. Vahan of Goghtn + | p558.056–058 | corrected |
| March 22, common | July 30 | 4 | Sts. Eugenius, Macarius, Valerius, (cycle) | St. Eugenia the Virgin, Her Father | p558.061–063 | corrected |
| March 22, common | August 1 | 4 | St. Gregory the Theologian (gen) | St. Gregory the Theologian | p558.065–066 | promoted |
| March 22, common | August 3 | 4 | The Hermit Sts. Tryphon, Barsauma  (gen) | Sts. Eugenius, Macarius, Valerius, | p558.071–074 | corrected |
| March 22, common | August 4 | 4 | Sts. Andrew the General and His Ar (gen) | Sts. Andrew the General and His Ar | p558.075–076 | promoted |
| March 22, common | August 6 | 4 | Sts. Adrian and His Wife Natalia,  (gen) | Sts. Adrian and His Wife Natalia,  | p558.079–080 | promoted |
| March 23, leap | July 24 | 5 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Cyricus and His Mother Julitt | p558.049–050 | corrected |
| March 23, leap | July 28 | 5 | St. Vahan of Goghtn (cycle) | St. Vahan of Goghtn + | p558.056–058 | corrected |
| March 24, common | July 25 | 2 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Cyricus and His Mother Julitt | p558.049–050 | corrected |
| March 24, common | July 29 | 2 | St. Vahan of Goghtn + (cycle) | St. Vahan of Goghtn + | p558.056–058 | corrected |
| March 24, common | August 1 | 2 | Sts. Eugenius, Macarius, Valerius, (cycle) | St. Eugenia the Virgin, Her Father | p558.061–063 | corrected |
| March 24, common | August 5 | 2 | The Hermit Sts. Tryphon, Barsauma  (gen) | Sts. Eugenius, Macarius, Valerius, | p558.071–074 | corrected |
| March 29, common | July 28 | 13 | Sts. Theodosius and the Children o (cycle) | Sts. Cyricus and His Mother Julitt + | p574.021–024 | corrected |
| March 29, common | July 30 | 13 | Sts. Cyricus and His Mother Julitt + (cycle) | St. Vahan of Goghtn + | p574.025–027 | corrected |
| March 29, common | August 3 | 13 | St. Vahan of Goghtn + (cycle) | Sts. Eugenius, Macarius, Valerius, | p574.034–035 | corrected |
| March 29, leap | July 28 | 1 | Sts. Theodosius and the Children o (cycle) | St. Vahan of Goghtn + | p574.004–015 | corrected |
| March 29, leap | July 30 | 1 | Sts. Cyricus and His Mother Julitt + (cycle) | The Hermit Sts. Tryphon, Barsauma  | p574.004–015 | corrected |
| March 29, leap | August 3 | 1 | St. Vahan of Goghtn + (cycle) | Sts. Eugenius, Macarius, Valerius, | p574.034–035 | corrected |
| March 30, common | July 29 | 18 | Sts. Theodosius and the Children o (cycle) | St. Vahan of Goghtn + | p576.037–039 | corrected |
| March 30, common | July 31 | 18 | Sts. Cyricus and His Mother Julitt + (cycle) | The Hermit Sts. Tryphon, Barsauma  | p576.042–044 | corrected |
| March 30, common | August 4 | 18 | St. Vahan of Goghtn + (cycle) | Sts. Eugenius, Macarius, Valerius, | p576.052–053 | corrected |
| March 30, leap | July 29 | 2 | Sts. Theodosius and the Children o (cycle) | St. Vahan of Goghtn + | p576.037–039 | corrected |
| March 30, leap | July 31 | 2 | Sts. Cyricus and His Mother Julitt + (cycle) | The Hermit Sts. Tryphon, Barsauma  | p576.042–044 | corrected |
| March 30, leap | August 4 | 2 | St. Vahan of Goghtn + (cycle) | Sts. Eugenius, Macarius, Valerius, | p576.052–053 | corrected |
| April 1, leap | July 28 | 7 | Holy Fathers Sts. Athanasius and C + (cycle) | St. Gregory the Theologian | p580.039–050 | corrected |
| April 1, leap | July 30 | 7 | Sts. Cyricus and His Mother Julitt + (gen) | Sts. Cyricus and His Mother Julitt + | p580.056–059 | promoted |
| April 2, common | July 29 | 7 | Second day of the Transfiguration + (cycle) | St. Gregory the Theologian | p582.057 | corrected |
| April 2, common | July 31 | 7 | The Hermit St. Anton + (cycle) | Sts. Cyricus and His Mother Julitt + | p582.061–064 | corrected |
| April 2, common | August 3 | 7 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Eugenius, Macarius, Valerius, | p583.001–002 | corrected |
| April 2, leap | July 29 | 5 | Second day of the Transfiguration + (cycle) | St. Gregory the Theologian | p582.057 | corrected |
| April 2, leap | July 31 | 5 | The Hermit St. Anton + (cycle) | Sts. Cyricus and His Mother Julitt + | p582.061–064 | corrected |
| April 2, leap | August 3 | 5 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Eugenius, Macarius, Valerius, | p583.001–002 | corrected |
| April 3, common | August 1 | 14 | The Hermit St. Anton + (cycle) | Sts. Cyricus and His Mother Julitt + | p585.002–005 | corrected |
| April 3, common | August 2 | 14 | Sts. Theodosius and the Children o (cycle) | St. Vahan of Goghtn + | p585.006–009 | corrected |
| April 3, common | August 4 | 14 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Eugenius, Macarius, Valerius, | p585.010–011 | corrected |
| April 3, leap | August 1 | 4 | The Hermit St. Anton + (cycle) | St. Vahan of Goghtn + | p584.055–066 | corrected |
| April 3, leap | August 2 | 4 | Sts. Theodosius and the Children o (cycle) | St. Eugenia the Virgin, Her Father | p584.055–066 | corrected |
| April 3, leap | August 4 | 4 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Eugenius, Macarius, Valerius, | p585.010–011 | corrected |
| April 6, common | August 2 | 13 | Sts. Peter the Patriarch, Blaise t (cycle) | St. Gregory the Theologian | p591.035 | corrected |
| April 6, common | August 4 | 13 | The Hermit St. Anton + (cycle) | Sts. Eugenius, Macarius, Valerius, | p591.039–041 | corrected |
| April 6, common | August 5 | 13 | Sts. Theodosius and the Children o (cycle) | Sts. Andrew the General and His Ar | p591.042–043 | corrected |
| April 6, common | August 7 | 13 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Adrian and His Wife Natalia,  | p591.044–045 | corrected |
| April 6, leap | August 2 | 6 | Sts. Peter the Patriarch, Blaise t (cycle) | St. Gregory the Theologian | p591.035 | corrected |
| April 6, leap | August 4 | 6 | The Hermit St. Anton + (cycle) | Sts. Eugenius, Macarius, Valerius, | p591.039–041 | corrected |
| April 6, leap | August 5 | 6 | Sts. Theodosius and the Children o (cycle) | Sts. Andrew the General and His Ar | p591.042–043 | corrected |
| April 6, leap | August 7 | 6 | Sts. Cyricus and His Mother Julitt + (cycle) | Sts. Adrian and His Wife Natalia,  | p591.044–045 | corrected |
| April 7, common | August 5 | 9 | The Hermit St. Anton + (cycle) | Sts. Eugenius, Macarius, Valerius, | p593.044–056 | corrected |
| April 7, leap | August 5 | 6 | The Hermit St. Anton + (cycle) | Sts. Abraham and Khoren, Moneyless | p593.044–056 | corrected |
| April 10, leap | January 28 | 3 | St. Gregory the Theologian (cycle) | Sts. Eugenius, Macarius, Valerius, | p601.062 | corrected |
| April 10, leap | January 30 | 3 | Sts. Cyprian the Bishop, the Forty (cycle) | St. Gregory the Theologian | p601.063 | corrected |
| April 11, common | January 30 | 16 | St. Gregory the Theologian (gen) | St. Gregory the Theologian | p601.063 | promoted |
| April 11, common | November 15 | 16 | Sts. Andrew the General and His Ar (cycle) | Sts. Abraham and Khoren, Moneyless | p600.063–066 | corrected |
| April 11, common | November 16 | 16 | Sts. Adrian and His Wife Natalia,  (cycle) | Sts. Andrew the General and His Ar | p600.067–068 | corrected |
| April 11, common | November 18 | 16 | Sts. Abraham and Khoren, Moneyless (cycle) | Sts. Adrian and His Wife Natalia,  | p600.071–073 | corrected |
| April 13, leap | January 28 | 7 | St. Gregory the Theologian (cycle) | Sts. Eugenius, Macarius, Valerius, | p608.009 | corrected |
| April 13, leap | January 29 | 7 | Sts. Cyprian the Bishop, the Forty (cycle) | Sts. Andrew the General and His Ar | p608.010–011 | corrected |
| April 13, leap | January 31 | 7 | Sts. Athenogenes the Bishop and th (cycle) | Sts. Adrian and His Wife Natalia,  | p608.012–013 | corrected |
| April 14, common | January 28 | 12 | St. Gregory the Theologian (cycle) | Sts. Eugenius, Macarius, Valerius, | p608.009 | corrected |
| April 14, common | January 29 | 12 | Sts. Cyprian the Bishop, the Forty (cycle) | Sts. Andrew the General and His Ar | p608.010–011 | corrected |
| April 14, common | January 31 | 12 | Sts. Athenogenes the Bishop and th (cycle) | Sts. Adrian and His Wife Natalia,  | p608.012–013 | corrected |
| April 17, leap | January 28 | 6 | St. Gregory the Theologian (cycle) | Sts. Eugenius, Macarius, Valerius, | p617.035 | corrected |
| April 18, leap | January 27 | 5 | Sts. Eugenius, Macarius, Valerius, (cycle) | St. Eugenia the Virgin, Her Father | p619.036–047 | corrected |
| April 18, leap | January 29 | 5 | St. Gregory the Theologian (cycle) | Sts. Eugenius, Macarius, Valerius, | p619.036–047 | corrected |
| April 21, leap | January 29 | 3 | St. Gregory the Theologian (cycle) | St. Eugenia the Virgin, Her Father | p627.034–054 | corrected |
| April 21, leap | January 30 | 3 | Sts. Cyprian the Bishop, the Forty (cycle) | Sts. Andrew the General and His Ar | p627.034–054 | corrected |
| April 21, leap | February 1 | 3 | Sts. Athenogenes the Bishop and th (cycle) | Sts. Adrian and His Wife Natalia,  | p627.034–054 | corrected |
| April 21, leap | February 10 | 3 | Sts. Sophia and Her Three Daughter (cycle) | St. Gregory the Theologian | p627.034–054 | corrected |
| April 22, common | January 29 | 6 | St. Gregory the Theologian (cycle) | Sts. Cyprian the Bishop, the Forty | p627.055–056 | corrected |
| April 22, common | January 30 | 6 | Sts. Cyprian the Bishop, the Forty (cycle) | Sts. Athenogenes the Bishop and th | p627.057–059 | corrected |
| April 22, common | February 1 | 6 | Sts. Athenogenes the Bishop and th (cycle) | Holy Forefathers: Adam, Abel, Seth | p627.061–062 | corrected |
| April 22, common | February 10 | 6 | Sts. Sophia and Her Three Daughter (cycle) | Sts. Thaddeus Apostle of Armenia a | p628.001–002 | corrected |
| April 23, leap | January 27 | 2 | Sts. Eugenius, Macarius, Valerius, (gen) | Sts. Eugenius, Macarius, Valerius, | p633.004–005 | promoted |
| April 23, leap | January 31 | 2 | Sts. Athenogenes the Bishop and th (cycle) | Sts. Cyprian the Bishop, the Forty | p633.013–014 | corrected |
| April 23, leap | February 1 | 2 | The Hermit Sts. Tryphon, Barsauma  (gen) | Sts. Athenogenes the Bishop and th | p633.016–018 | corrected |
| April 23, leap | February 3 | 2 | St. Eugenia the Virgin, Her Father (gen) | Holy Forefathers: Adam, Abel, Seth | p633.020–021 | corrected |
| April 23, leap | February 12 | 2 | Sts. Andrew the General and His Ar (gen) | Sts. Thaddeus Apostle of Armenia a | p633.035–036 | corrected |

Level of each fix: data (the laydown row), not code. The three engine changes are general:
the name comes from the record's canon list; February 13 composes the printed saint with
the eve; the companion override is gone.

## 6. Found here; 6.2 to 6.4 since built

### 6.1 Leap years with Easter March 27 (2016): no printed note
Section Զ prints Peter on July 23 (p569.032–034) and Athanasius, Cyril and the Theologian on
July 30 (p569.045–046), both image checked, and has no leap note. A leap year ԷԶ has already
kept Peter on January 16 under Է (p571.010–012). sacredtradition.am 2016 serves Athanasius
and Cyril on July 23 and the Theologian alone on July 30, the move the print writes out for
the pair ԺԹ. The branch keeps the site's answer in two laydown rows with no line ids, basis
"not printed". Decided 2026-12-09: the site is kept, under inferred rule IR-1 (`inferred-rules.md`).

### 6.2 The validated table replays saints the print does not put there (built)
In year-types with no cached year, the table's `{Zone}Saint` coordinate names one saint and
the printed section another: 375 days, 48 day-cells, 21 year-types (after discounting
differences that are only a companion in the name). The printed rows were already in the
laydown; they did not fire because the table was asked first.

**Built** (branch `build/tier`): the tier of section 6.4 serves the printed row on these
days. Of the 375, the 28 of Easter March 22 had already come right when the summer pins
were taken from the source; the other 347, in 20 year-types, changed saint and readings.
Five more days changed readings on a leap row of inferred rule IR-1 (August 1 in 2048,
2268, 2336 and 2420; July 31, 2488), and 95 days changed only a companion in the name
(for example January 17 or 18 in 55 years, where the table named Tryphon beside Anton and
the section keeps Tryphon on a day of his own). The table below is the record of what the
engine served before; "print" is what it serves now.

| Year-type | Days | Dates: engine vs print |
|---|---|---|
| March 22, common | 28 | July 6: engine «Sts. Athenogenes the Bishop and the Ten Disciples and Five Martyrs»; print cyprian_martyrs_and_virgins | July 7: engine «Holy Forefathers: Adam, Abel, Seth, Enos, Enoch, Noah, Melchizedech...»; print athenogenes_the_bishop_disciples_martyrs | July 9: engine «Holy Maccabees: Eleazar the Priest, Shamuna and Her Seven Sons»; print forefathers_adam_abel_seth | July 11: engine «Sts. Thaddeus Apostle of Armenia and Sandoukht the Virgin»; print gregory_the_illuminator_sons_and_grandsons | July 13: engine «Holy Twelve Prophets: Hosea, Amos, Micah, Joel, Obadiah, Nahum, Hab...»; print maccabees_eleazar_the_priest | July 14: engine «Sts. Sophia and Her Three Daughters Pistis, Elpis, and Agape»; print twelve_prophets_hosea_amos | July 18: engine «St. Gregory the Illuminator's Sons and Grandsons: Sts. Aristakes, V...»; print peter_the_patriarch_blaise |
| March 25, common | 12 | July 21: engine «The Hermit St. Anton»; print peter_the_patriarch_blaise |
| March 26, common | 15 | July 22: engine «The Hermit St. Anton»; print peter_the_patriarch_blaise |
| March 26, leap | 4 | July 22: engine «The Hermit St. Anton»; print peter_the_patriarch_blaise |
| March 28, leap | 25 | January 17: engine «Sts. Theodosius and the Children of Ephesus»; print peter_the_patriarch_blaise | July 24: engine «Holy Fathers Sts. Athanasius and Cyril of Alexandria»; print hermit_st_anton | August 3: engine «Sts. Andrew the General and His Army, and Callinicus and Diomedes t...»; print hermit_sts_tryphon_barsauma | August 5: engine «Sts. Adrian and His Wife Natalia, and Theodore Stratelates and Eleu...»; print eugenius_macarius_valerius_candidus | July 31: engine «St. Gregory the Theologian»; print fathers_athanasius_and_cyril + gregory_the_theologian |
| March 29, common | 52 | January 17: engine «Sts. Theodosius and the Children of Ephesus»; print peter_the_patriarch_blaise | July 25: engine «Holy Fathers Sts. Athanasius and Cyril of Alexandria»; print hermit_st_anton + hermit_sts_tryphon_barsauma | July 27: engine «Sts. Cyricus and His Mother Julitta — Sts. Gordius, Polyeuctus and ...»; print theodosius_and_the_children | August 1: engine «St. Gregory the Theologian»; print fathers_athanasius_and_cyril + gregory_the_theologian |
| March 29, leap | 3 | January 18: engine «Sts. Theodosius and the Children of Ephesus»; print hermit_st_anton | July 25: engine «Holy Fathers Sts. Athanasius and Cyril of Alexandria»; print theodosius_and_the_children | August 1: engine «St. Gregory the Theologian»; print fathers_athanasius_and_cyril + gregory_the_theologian |
| March 30, common | 54 | January 18: engine «Sts. Theodosius and the Children of Ephesus»; print hermit_st_anton | July 26: engine «Holy Fathers Sts. Athanasius and Cyril of Alexandria»; print theodosius_and_the_children | August 2: engine «St. Gregory the Theologian»; print fathers_athanasius_and_cyril + gregory_the_theologian |
| April 6, leap | 6 | January 24: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print hermit_sts_tryphon_barsauma |
| April 7, common | 9 | January 24: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print hermit_sts_tryphon_barsauma |
| April 10, common | 54 | November 14: engine «Sts. Andrew the General and His Army, and Callinicus and Diomedes t...»; print abraham_and_khoren_moneyless + theodoron_the_martyr | November 15: engine «Sts. Adrian and His Wife Natalia, and Theodore Stratelates and Eleu...»; print andrew_the_general_and_martyrs | November 17: engine «Sts. Abraham and Khoren, Moneyless Physicians Cosmas and Damian, an...»; print adrian_and_his_wife |
| April 10, leap | 12 | January 26: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print eugenia_the_virgin_and_family | November 14: engine «Sts. Andrew the General and His Army, and Callinicus and Diomedes t...»; print abraham_and_khoren_moneyless + theodoron_the_martyr | November 15: engine «Sts. Adrian and His Wife Natalia, and Theodore Stratelates and Eleu...»; print andrew_the_general_and_martyrs | November 17: engine «Sts. Abraham and Khoren, Moneyless Physicians Cosmas and Damian, an...»; print adrian_and_his_wife |
| April 11, common | 16 | January 26: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print eugenia_the_virgin_and_family |
| April 13, leap | 14 | January 24: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print hermit_sts_tryphon_barsauma | February 2: engine «St. Gregory the Illuminator's Sons and Grandsons: Sts. Aristakes, V...»; print gregory_the_theologian |
| April 14, common | 24 | January 24: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print hermit_sts_tryphon_barsauma | February 2: engine «St. Gregory the Illuminator's Sons and Grandsons: Sts. Aristakes, V...»; print gregory_the_theologian |
| April 14, leap | 8 | January 29: engine «Holy Maccabees: Eleazar the Priest, Shamuna and Her Seven Sons»; print eugenia_the_virgin_and_family | January 30: engine «Holy Twelve Prophets: Hosea, Amos, Micah, Joel, Obadiah, Nahum, Hab...»; print andrew_the_general_and_martyrs | February 1: engine «Sts. Sophia and Her Three Daughters Pistis, Elpis, and Agape»; print adrian_and_his_wife | February 3: engine «St. Gregory the Illuminator's Sons and Grandsons: Sts. Aristakes, V...»; print gregory_the_theologian |
| April 17, leap | 6 | January 26: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print hermit_sts_tryphon_barsauma |
| April 18, common | 10 | January 26: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print hermit_sts_tryphon_barsauma |
| April 18, leap | 5 | January 31: engine «St. Sahak I the Parthian, Patriarch of Armenia»; print gregory_the_theologian |
| April 19, common | 13 | January 31: engine «St. Sahak I the Parthian, Patriarch of Armenia»; print gregory_the_theologian |
| April 25, common | 5 | January 26: engine «Sts. Eugenius, Macarius, Valerius, Candidus and Aquila»; print hermit_sts_tryphon_barsauma |

### 6.3 Printed transfers and joined days the engine did not make (built)
Outside the three windows. The preface (p555.026–029, image checked): «զորս յիշէ այս Երկրորդ
հատորս, գիտացիր զի փոփոխին այնպիսիքն յայնմ ամի» ("those which this Second Volume mentions
are the ones that change in that year"). All rows below were read on the images.

| Section (Easter) | Printed | Lines | Engine before, a year of the type |
|---|---|---|---|
| Ա (Mar 22) | Jan 17 Sat: Birth of John the Forerunner | p557.021–022 | 2285: Peter, Blaise, Absalom; the Forerunner is not named that January |
| Ա (Mar 22) | Feb 21 Sat: Cyril of Jerusalem, joined with the patriarchs John | p557.039–044 | 2285: the patriarchs John only |
| Դ (Mar 25) | Jan 20 Sat: John the Forerunner; Jan 22 Mon: Sargis joined with the Atomians | p564.023–030 | 2035: Jan 20 Sargis; Jan 22 Atomians with Mark |
| Ը (Mar 29) | Mon after Sargis Sunday (printed «28. Բշ.»; Monday is the 26th): Atomians joined with Theodore the soldier | p573.049–051 | 2043: Jan 26 Atomians with Mark; Jan 28 Wednesday fast |
| Ձ (Apr 7) | Feb 11 Mon: Vardanants (its Thursday is Feb 14, the Presentation) | p593.013 | 2075: Mark the bishop and companions |
| Ո (Apr 14) | Feb 12 Tue: Sukiasians joined with the Voskians | p608.018–019 | 2047: Sukiasians alone |
| Ր (Apr 22) | Mar 17 Sat (printed «7»): Cyril joined with the patriarchs John; Mar 24: Descent into the Pit; Apr 7: Annunciation alone | p628.017–025 | 2057: Mar 17 Cyril; Mar 24 the patriarchs John; Apr 7 Pit with Annunciation |

How the survey was made: every row of all 36 sections that names one of some forty
non-pool feasts was compared by name with what the engine serves on that date in a common
year of the type (and a leap year for March onward). Rows naming a feast outside that list,
and leap years' January–February (read from the next section), were not compared. Other
joined days the engine already makes (for example Ձ Feb 4, Atomians with Mark; Ն Jan 31,
Sahak moved because of the Presentation) passed.

**Built.** All seven are served as printed. The first (Ա, January 17) had already been made
by the John the Forerunner tier on branch `verify/presentation-eve`. The rows are in the
laydown with their line ids, twelve in all, each with a note saying whose day the moved
feast left: the eleven days of the table above and section Ս's joint Monday (p619.064–065,
Atomians named before Sargis, decided under IR-2). They cover the 94 pre-Lent cohort days
`verification-verify-prelent.md` left as a best guess.

Added 2026-12-10: section Ս's December 5 (p621.024–027), Gregory and Nicholas named in
November 25's order, where the other four sections with this Saturday name Nicholas first.
Served as printed in the 23 Easter-April-19 years of 1924–2532; the table keeps the
Nicholas-first correction for the other four (`docs/sources/inferred-rules.md`, "IR-2
applied to December 5").

Added 2026-12-30 (maintainer): nine rows of the pre-Lent cohort that the engine already
served as printed (`verification-verify-prelent.md`, `verification-verify-presentation-eve.md`),
laid down so that their lines are cited. Each was re-read on the book-wide text and the
draft. Ghevond heads a row, so `engine._SECOND_VOLUME_FEAST_CANONS` holds his canon
(p465.042–057, the cohort's readings). No reading, name or id changes on any day of
1924–9998. The rows' lines are in `Basis` and the `Services` items' `lines` on 1,820 days
of 1924–9998 (139 of 1924–2532, 10 of 2001–2027), on 17 dates of 15 year types; on the
Ghevondians' and Sahak's days only the items' `lines` change (no `Basis` entry cites a
row there). The tier of 6.4 serves a row on five dates of year types with no cached year,
and there the day's `Source` becomes `second-volume-cycle` (marked * below). On these
dates the cohort's own label also names Mark, as the cohort names him beside the Atomians
in every year. `_drop_owned_companions` drops him later, so the served name is the
row's either way. The label below the tier still differs from the row's, though, so
rule 4 of 6.4 does not hold and the tier serves the day. Two other uncached cells keep
their `Source`:

- Մ February 7 (Easter April 10, and April 9 in a leap year): the cohort already serves
  the row's name and readings, so the tier stands aside.
- Պ February 13 in a leap year with Easter April 15: `_second_volume_row` leaves every
  February 13 to the tiers below it, and the validated table serves the row's name and
  readings there.

| Row | Lines | Year types (dates) | Days 1924–9998 (1924–2532) |
|---|---|---|---|
| Ա Jan 19 Mon: Sargis, — and the Atomians | p557.026–029 | Mar 22* | 29 (4) |
| Բ Jan 20 Mon: Sargis, — and the Atomians | p560.038–041 | Mar 22 leap*, Mar 23* | 56 (0) |
| Գ Jan 21 Mon: Sargis, — and the Atomians | p562.015–018 | Mar 23 leap, Mar 24* | 111 (7) |
| Ճ Feb 6 Mon: Atomians, — and Mark | p597.046–048 | Apr 8 leap, Apr 9 | 281 (22) |
| Ճ Feb 13 Mon: the Ghevondians, on Mark's Monday | p597.049 | Apr 8 leap, Apr 9 | 281 (22) |
| Մ Feb 7 Mon: Atomians, — and Mark | p599.042–043 | Apr 9 leap, Apr 10 | 269 (22) |
| Պ Feb 13 Mon: Atomians, — and the Sukiasians | p613.004 | Apr 15 leap, Apr 16 | 277 (23) |
| Ջ Feb 15 Tue: Atomians, — and the Sukiasians | p615.033–035 | Apr 16 leap*, Apr 17 | 258 (21) |
| Ն Jan 31 Sat: Sahak | p603.064–066 | Apr 11 leap, Apr 12 | 258 (18) |

Added 2026-12-30 (maintainer): 114 rows the First Volume's grid and rubrics do not give,
and two of John the Forerunner, all days the engine already served as printed, laid down
so that their lines are cited. Each was re-read on the book-wide text and the draft: the
lines, the printed day and weekday (Չ's December 4 is printed «4. Դշ.», a Wednesday, on a
Tuesday: errata §2), the canons and the joins. None heads a pool canon, so each head has
its canon in `engine._SECOND_VOLUME_FEAST_CANONS`, the validated table's entry at the
canon's own coordinate, with its First Volume lines. A row that packs a companion onto
the head's line is served as the one joined id 3.0.0 serves, with the head's readings.

| Rows | Sections | Canon (First Volume) |
|---|---|---|
| Aug 26 Sat: Thomas alone; Sep 2 Sat: James and Simon, «Զգիրք և զաւետարանն սուրբ Յակոբայ պահոց երեքշաբաթի աւուրն կարդա» (Լ «երեքշաբաթ», Ճ «զաւետարանն,»); Sep 9 Sat: the Council of Nicaea | Ե, Լ, Ճ, Պ, Ց | p525.053; p546.037 (the Tuesday of St. James's fast, by the rubric); p526.065 |
| Nov 25 Sat: Gregory and Nicholas | Ե, Լ, Ճ, Պ, Ց | p544.001 |
| Nov 25 Mon: Juliana and Basilla, — and Abraham and Khoren, — and Asdvadzadour | Գ, Ժ, Ձ, Ո, Տ | p544.023 |
| Nov 29 Mon: Juliana and Basilla, — and Indes and Domna | Է, Ծ, Յ, Ռ, Փ | p544.023 |
| Monday: Gennaro and Mercurius, — and Hakovik and Themistocles (Dec 1 to 6) | 30 sections | p545.007 |
| Tuesday after: Cornelius (Dec 2), Menas (Dec 3), the Fathers of Egypt (Dec 7) or Abgar (Dec 4 to 6) | 30 sections | p546.037, p546.024, p545.036, p547.065 |
| Dec 5 Sat: Nicholas, then Gregory | Ա, Ը, Կ, Ն | p545.060 |
| Dec 20 Mon: Ignatius, Addai and Maruta, — and Theopemptus; Dec 21 Tue: Abgar | Է, Ծ, Յ, Ռ, Փ | p547.010, p547.065 |
| Dec 22 Mon: Abraham and Khoren, — and Asdvadzadour | Բ, Թ, Հ, Շ, Վ | p547.090 |
| Dec 22 Sat: Basil (the Nativity fast, Dec 30 to Jan 5, holds no Saturday before the eve) | Դ, Ի, Ղ, Չ, Ր | p549.065 |
| Jan 18 or 19 Sat: John the Forerunner, on the Saturday after the Fast of the Catechumens | Բ, Գ | p460.056 |

Fourteen of the Abgar rows print after his name that the book and Gospel are Theodosius's
(«Գիրք և աւետարան Թէոդոսինն են», p612.009, and its variants). Theodosius's canon
(p461.017–031) and Abgar's (p547.065–078) print the same Wisdom 6.2–10, 1 Timothy 2.1–7
and Luke 7.1–10, and differ only in the last verse of Isaiah 45 (v. 2, p461.026; v. 3,
p547.074). Since 2026-12-30 (the maintainer's decision: printed, no inferred rule) those
rows' `reads` column names Theodosius's canon, and the engine serves his Book and Gospel on
them in every year type, Isaiah 45.1–2 (`engine._serve_second_volume_reads`), with Abgar's
psalm (p547.070), which the rubric does not name: 244 days in 1924–2532, 10 in 2001–2026,
where the source has Abgar's canon (`dev/source_corrections.SECOND_VOLUME_READS_DAYS`). The
six sections that move him without the rubric (Դ, Ե, Զ, Է, Ի, Ճ), and his Saturdays, read
his own.

Laying down the rows themselves changed no reading, name, id, `Source` or `Confidence` on
any day of 1924–9998, in English, or of 2001–2027 in Armenian (a sweep of every response
against `main`); the only readings changed since are the Abgar Tuesdays above. The rows'
lines are in the `Services` items' `lines` on 26,158 days of 1924–9998 (1,967 of
1924–2532, 87 of 2001–2027), in 231 cells: 17 dates of 68 year types. On 13,398 of those
days (1,010; 46) a `Basis` entry cites the row too: 117 cells, where the day keeps two or
more canons and IR-2's entry cites their lines. In every year type the ladder below the
tier already serves the row, so the tier stands aside (rule 4 of 6.4).

| Row | Days in 2001–2532 | Readings | Changed |
|---|--:|---|---|
| Ա Feb 21: Cyril, — and the patriarchs John | 4 | Cyril's (p468.030–043) | name and readings |
| Դ Jan 20: John the Forerunner | 12 | John's (p460.056–074) | name and readings |
| Դ Jan 22: Sargis, — and the Atomians | 12 | Sargis's (p464.011–025) | name and readings |
| Ը Jan 26: Atomians, — and Theodore | 18 | Atomians' (p464.046–059) | name |
| Ձ Feb 4: Atomians, — and Mark | 15 | Atomians' | name |
| Ձ Feb 11: Vardanank | 15 | Vardanank's (p465.065–080) | name and readings |
| Ո Feb 12: Sukiasians, — and the Voskians | 19 | Sukiasians' (p464.060–073) | name |
| Ս Feb 16: Atomians, — and Sargis | 18 | Atomians' | name and readings |
| Ր Mar 17: Cyril, — and the patriarchs John | 13 | Cyril's | name |
| Ր Mar 24: Descent into the Pit | 13 | the Pit's (p470.020–042) | name and readings |
| Ր Apr 7: the Annunciation | 13 | the Annunciation's seven (p486.065–p487.008) | name; was a best guess naming the Pit too |

The readings of each moved feast are its own First Volume canon, which the engine already
held at the feast's usual coordinate in the validated table (John, the Vardanank, Cyril,
the Pit), in the pre-Lent cohort (Sargis, the Atomians, the Sukiasians) or in the Canon of
the Annunciation. The canon lines above were compared with the held readings in the
transcription, not on the images; John's Malachi reading is printed Դ. 5–7 and cited 4.4–6
as the site numbers it.

Withdrawal. In every case the day a moved feast leaves is itself a printed row or the
Presentation, so the row on that day is what withdraws it: in Ր the Pit's row takes the
patriarchs' Saturday and the Annunciation's row takes the Pit's; in Ձ the Vardanank's row
takes Mark's Monday. No feast of these rows is kept twice or dropped in any year of its
type (`tests/test_second_volume_row.py`), and over the whole of 2001–2532 the count of
commemorations kept twice in one liturgical year fell from 199 to 0.

### 6.4 One rule for 6.2 and 6.3 (built)
`_tier_second_volume_row`, first on the ladder, consulted only for year-types the cache
never saw (an Easter month-day and parity with no year in 2001–2026; 42 of the 62 types,
300 of the 532 years). A leap year's January and February are read from the first letter's
section, as section 2 explains.

1. A printed row naming a feast on a date outranks the table's replayed coordinate there.
2. A feast the row moves is withdrawn from its usual coordinate in that year. As built,
   the print's own row on the vacated day does this (see 6.3); there is no separate
   withdrawal rule, because no case needs one.
3. Feasts joined on one line (the dash «— և») are served together, readings from the
   first-named, as the cycle tier already does for the pools.
4. Where the ladder below already serves the row, with the same name and readings and not
   as a best guess, the tier stands aside and the day keeps its `Source` (2,300 or so table
   days, and the cycle tier's own).
5. A day served from a printed row is `Source: second-volume-cycle`, `Confidence:
   source-derived`. A day that rests on a row the print does not have is `Confidence:
   inferred-rule`, with a Note naming IR-1 and `inferred-rules.md` (16 days: pairs ՂՁ, ՀԿ
   and ԿԾ).

Year-types the cache has seen keep the table untouched, so "0 wrong table hits" is not
weakened: no day of 2001–2027 changes. In all, 618 days of 2028–2532 changed.

Not done: the laydown was not extended to every printed row (about 1,800 more, most of
them Sundays and fixed feasts that need no rule). It holds the saint pools and the rows
of 6.3 (twelve, then December 5, the nine cohort rows and the 116 saint rows of
2026-12-30). The survey behind 6.3 compared some forty non-pool feasts by name and did not compare a leap year's
January and February; a transfer outside that survey would still be
served from the table. Two leap pairs with a cached year (ԷԶ, 2016; ԻԺ, 2024) are not
touched by this tier, so their IR-1 days are served as before: July 23 and 30 by the cycle
tier as `source-derived`, January 18 by the table.

### 6.5 Served-range names on table days (not this tier)
2009-01-26 (print and site: Vahan with Eugenia, p603.046–047; engine: Vahan), 2015-01-22 and
2026-01-22 (print and site: Cyricus with Vahan and Gordius, p588.039–042; engine: Cyricus
with Gordius), 2018-07-28 (print and site: Athanasius and Cyril with the Theologian,
p580.051–052; engine: Athanasius and Cyril). Readings agree. The companion is removed by
the name overlay. On 2024-01-18 engine and site name Anton alone; the row adds Tryphon
(p580.013–015).

## 7. Versification and selection differences (recorded, not changed)

| Canon | Engine (= site) | Print, with incipit and explicit | Lines (image checked) |
|---|---|---|---|
| Anton | Proverbs 21.15–24 | ԻԱ. 16 «Ուրախութիւն արդարոյ» – v. 24 | p461.007–008 |
| Theodosius | Wisdom 6.1–9 | Զ. 2 «Լուարուք թագաւորք» – v. 10 «եւ մի՛ սխալիցիք» | p461.023–025 |
| Abraham and Khoren | Wisdom 5.15–17 | Ե. 16 «Բայց արդարքն» – v. 18 «՚ի թշնամեաց» | p548.002–003 |
| Forefathers | Numbers 20.23–29 | Ի. 23 «Եւ խօսեցաւ տէր» – v. 30 «տունն իսրայելի» | p518.011–012 |
| Forefathers | Genesis in ten short passages; 1 Samuel 15.34–35 and 25.1 | Genesis Դ. 1 «Եմուտ ադամ առ եւա» – Ծ. 26 «՚ի տապանի»; 1 Kgdms ԺԵ. 34 «Եւ գնաց սամուէլ» – ԺԶ. 13 «յարիմաթեմ» | p518.008–009, p518.016–017 |
| Twelve Prophets | Hosea 10.12; Obadiah 1.21; Habakkuk 1.2–3; Haggai 2.10; Malachi 1.6 | Ժ. 11–12; Ա. 20–21; Ա. 1–3; Բ. 7–10; Ա. 4–6, each opening «Այսպէս ասէ տէր» | p518.084, p518.091–092, p519.004, p519.007–008, p519.011–012 |
| Sophia | Hosea 14.6–7 | ԺԴ. 6 «Այսպէս ասէ տէր» – v. 9 «եղիցի եփրեմայ» | p519.029–030 |
| Adrian | John 16.1–4 | ԺԶ. 1 «Զայս խօսեցայ» – v. 5 «ընդ ձեզ էի» | p527.028–029 |

## 8. Print typos and transcription readings

Print typos (image checked): p600.049 «28» for 23 October; p628.017 «7» for 17 March;
p461.066 «ա. Պետրոս» for 2 Peter; p466.001 Ezekiel «Դ. 16» for Գ. 16 (the Ephesus canon,
p519.057, has Գ); p518.015 Joshua end verse «23» for 33; weekday abbreviations that do not
fit the section grid at p605.067, p610.021, p619.010, p564.033, p566.069, p573.049, p611.065,
p612.008.

Transcription: p610.038 has «ՁՈ»; the image reads «ՉՈ».

A reading the image reversed: I took p618.042 «՚ի Զ տարեգիրն» for a misreading of Ջ, the
neighbouring letter. The image reads Զ. The laydown now cites section Զ (p570.031–040).
Nothing served changes, because Զ and Ջ (p616.038–046) print the same saints on the same
dates there.

## 9. Not verified, and what would settle it

- The canon lines in section 3 marked "=" were read from the transcription only.
- Rows of the 28 confirmed groups are flagged `image_checked` case by case in the
  review-cases file; those not flagged were read from the transcription.
- The cross-references in Ծ (p587.050–056), Փ (p636.079–085) and Մ (p599.034–037), and the
  ՆՅ note (p603.051–063), were not reopened on the images in the final pass. All their days
  are confirmed-unchanged or agree with sacredtradition.am 2004.
- The five inferred leap rows rest on reasoning from a note. A printed Տօնացոյց calendar for
  such a year, or the maintainer's reading of the note, would settle them.
- Whether an un-noted leap pair should be adjusted by analogy (6.1) is a question of intent
  the book does not answer.
