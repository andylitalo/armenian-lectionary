# Verification: the weeks between the Transfiguration and the Assumption

Branch `verify/summer`. Scope: the days from the Transfiguration (Easter+98) to the
Assumption that the engine flagged as uncertain, checked against the printed Տօնացոյց
(Jerusalem 1915). Counts are over 2001–2532. Line ids (`p519.041`) are those of the
book-wide transcription; "image-checked" means the line image was opened and read.

The case-by-case evidence, with every quoted line, is in
[`review-cases-verify-summer.json`](review-cases-verify-summer.json).

## Summary

| Sub-class (on `main`) | Days | Outcome on this branch |
|---|---|---|
| `algorithmic-estimate`, no readings | 164 | all served: 73 `source-derived`, 91 `best-guess` |
| `generative-continua` | 146 | tier retired; 81 `source-derived`, 65 `best-guess`; 1 reading changed (2488-08-04) |
| `first-volume-continua` (summer Sundays) | 33 | confirmed; `best-guess` → `source-derived` |
| `generative-saint` | 25 | 19 confirmed, 6 corrected (Eugenius) |

Found outside the four sub-classes and fixed: 126 `validated-table` days served the Fast of
the Assumption a week early (Easter April 14, leap April 13); 32 days of Easter March 22
had the saints after Vardavar one slot off.

No served reading or name in 2001–2027 changes. Suite: 396 tests, OK, 11 skipped.

## How the interval works in the book

Vardavar is Easter+98; the Assumption is the Sunday nearest August 15; the week before it
is the fast. Each Second Volume section states the interval on its Vardavar line:
«Միջոց ուտիքն վեց շաբաթ է» (p558.010–011, Easter March 22, image-checked), down to one
week for the latest Easters. The First Volume prints three ordinary weeks after Vardavar
(pp.516–519). Days of the interval, by Easter date:

| Easter | Vardavar → Assumption | Sundays borrowed |
|---|---|---|
| Mar 22–24 | 49 days | 4th, 5th, 6th |
| Mar 25–31 | 42 | 4th, 5th |
| Apr 1–7 | 35 | 4th |
| Apr 8–14 | 28 | none |
| Apr 15–21 | 21 | none (one printed week dropped) |
| Apr 22–25 | 14 | none (two dropped) |

## 1. The borrowed Sundays (33 days) — confirmed, promoted

**Rubric** (p519.041–049, image-checked):

> «Եթէ աստ ըստ ցուցանելոյ տարեգրոյն չորրորդ կիւրակէ հարկաւորեսցի՝ տես զկնի ութօրէից
> երկրորդ կիւրակէն. եթէ հի[նգ]երորդ եւս հարկաւորեսցի՝ տես զկնի ութօրէից երրորդ կիւրակէն։
> Իսկ եթէ վեցերորդ եւս հարկաւորեսցի՝ յայնժամ զկնի ութօրէից զառաջին կիւրակէն դիր աստ ՚ի
> տեղի չորրորդին. զերկրորդ կիւրակէն դիր աստ ՚ի տեղի հինգերորդին, եւ զերրորդ կիւրակէն դիր
> աստ ՚ի տեղի վեցերորդին. բայց զհարցսն ՚ի տարեգիրն տես։»

"If, as the year-letter shows, a fourth Sunday is needed here, see the second Sunday after
the Octave; if a fifth is needed too, see the third Sunday after the Octave. But if a sixth
is needed too, then put the first Sunday after the Octave here in the place of the fourth,
the second in the place of the fifth and the third in the place of the sixth; but see the
Harts' in the year-letter."

"After the Octave" is the pattern printed after the Theophany octave, p459.077–p460.051
(image-checked): three Sundays, each with its Wednesday and Friday, 1–2 Timothy with John.
The Second Volume confirms the six-week case under Ա (Easter March 22): «Ապայից առաջին
կիրակէ» on the Fourth Sunday (p558.045), «Ապայից երկրորդ կիրակէ» on the Fifth (p558.055),
«Ապայից երրորդ կիրակէ» on the Sixth (p558.069–070), all image-checked. Բ (March 23) and Գ
(March 24) refer to Ա with the dates one and two higher (p561.003–006, p562.050–053,
image-checked).

**Engine.** The 33 days are the Fourth to Sixth Sundays of Easter March 22 (4 years),
March 23 leap (5) and March 24 (2). They read the pattern's Sundays 1, 2, 3, as before and
as the 2008 cache does. **Verdict: confirmed.** They are now `source-derived`, and the
table keyed on Easter offsets is replaced by the rubric as a rule
(`engine._first_volume_summer_continua`, `_APA_SUNDAY_FOR`). The five- and four-week
Sundays are in the validated table and agree with the same rule (checked by
`tests/test_summer_continua.py` on every cached year).

## 2. The Wednesdays and Fridays of the borrowed weeks (164 withheld + 146 modal)

**Rubric** (p459.074–076, image-checked): «Նոյնպէս զկիւրակէսն, զչորեքշաբաթս և զուրբաթսն
դոցա հանդերձ Հարցիւքն իւրեանց՝ գիր տարւոյն ցուցանէ քեզ. զպատճէնն աստ տեսցես» — "Likewise
their Sundays, Wednesdays and Fridays, with their Harts', the letter of the year shows you;
the pattern you will see here." The pattern numbers its weekdays like its Sundays («Առաջին
չորեքշաբաթ» p459.091, «Երկրորդ ուրբաթ» p460.026, «Երրորդ չորեքշաբաթ» p460.040 …). So the
Wednesday and Friday after a borrowed Sunday are the pattern's Wednesday and Friday of the
same number. The Second Volume gives those weekdays only a Harts' (e.g. p558.077–078).

| Pattern day | Readings | Lines |
|---|---|---|
| Wed 1 | 1 Tim 2.8–3.13; John 2.12–22 | p459.091–p460.004 |
| Fri 1 | 1 Tim 4.1–12; John 2.23–3.12 | p460.005–011 |
| Wed 2 | 1 Tim 5.17–6.5; John 3.22–36 | p460.020–025 |
| Fri 2 | 2 Tim 2.3–14; John 5.31–47 | p460.026–030 |
| Wed 3 | 2 Tim 2.20–26; John 6.48–55 (engine: –54) | p460.040–045 |
| Fri 3 | 2 Tim 3.1–7; John 6.64–72 (engine: –71) | p460.046–051 |

**Six-week interval (66 days).** Weeks 4, 5, 6 read Wed/Fri 1, 2, 3. January has no pattern
weekday in these years. Easter March 23: 30 days, were `generative-continua`, match the 2008
cache, now `source-derived`. Easter March 22 and 24: 36 days, were withheld, now served
`source-derived` on the strength of the cross-references above. **Verdict: confirmed /
served.**

**Four-week interval, read as the rubric names it (88 days).** One week is borrowed, the
second, so Wed 2 and Fri 2. 51 days were `generative-continua` (Easter April 1; April 4
common, Wednesday) and match the cache (2010, 2018, 2021); 37 were withheld (April 2; April
3, Wednesday). Now `source-derived`. **Verdict: confirmed / served.**

**Four-week interval, where January already read the Second (156 days).** In January the
pattern is read by number from the octave, and for Easter April 2 (leap) to April 7 the
January interval reaches the Second Friday, and from April 4 (leap) the Second Wednesday.
The cache never repeats it: 2010 and 2021 read Fri 3; 2015 and 2026 read Wed 3 and Fri 3.
The book does not state this. It states the same principle for the pattern's saints, e.g.
p574.006–009 (image-checked): «զԱնտոնն մի՛ տօնիցես, զի տօնեցա[ւ] յառաջին գիրն Թ յետ
ծննդեանն» — "do not keep Anton, for he was kept under the first letter, Թ, after the
Nativity". The engine follows the cache with one rule — read number
max(2, weekdays of that kind read in January + 1) — and labels these days `best-guess`.
65 were `generative-continua` (64 unchanged; 2488-08-04, the one leap April 4 year, moves
from Wed 2 to Wed 3); 91 were withheld. **Verdict: cannot be settled from the source; a
maintainer decision** (follow the cache, as built, or repeat the Second as the letter of
the rubric implies).

Year-types of the four-week interval (Wednesday number, Friday number):

| Easter | common | leap |
|---|---|---|
| Apr 1 | 2, 2 | 2, 2 |
| Apr 2 | 2, 2 | 2, 3 |
| Apr 3 | 2, 3 | 2, 3 |
| Apr 4 | 2, 3 | 3, 3 |
| Apr 5–7 | 3, 3 | 3, 3 |

The five-week interval (Easter March 25–31) is wholly in the validated table and reads
Wed/Fri 2 and 3 in weeks 4 and 5; the rule reproduces it.

Open point, not changed: in leap years with Easter April 7 (6 years) January also holds the
pattern's Second *Sunday*, and the rubric still names it for the Fourth Sunday. The engine
follows the rubric.

## 3. `generative-saint` (25 days)

| Days | Year-type | Engine on `main` | Print | Verdict |
|---|---|---|---|---|
| 4 | Mar 22, Sat Aug 1 | Gregory the Theologian | p558.065–066 | confirmed |
| 4 | Mar 22, Mon Aug 3 | the Hermits (Tryphon …) | Eugenius, Macarius …, p558.071–072 | **corrected** |
| 4 | Mar 22, Tue Aug 4 | Andrew the General | p558.075–076 | confirmed |
| 4 | Mar 22, Thu Aug 6 | Adrian and Natalia | p558.079–080 | confirmed |
| 2 | Mar 24, Mon Aug 5 | the Hermits | Eugenius (Ա +2 days, p562.050–053) | **corrected** |
| 7 | Apr 1 leap, Mon Jul 30 | Cyriacus & Julitta, Gordius … | p580.056–058 | confirmed (name also carries Vahan, whom p580.060 puts on Tuesday) |

All lines image-checked. Fix: the tier reads Easter March 22 and 24 from the calendar the
Second Volume refers them to (held in the cycle data under March 23), shifted one day,
before the generic laydown (`engine._cross_referenced_summer_saint`). The cycle tier and
`second_volume_cycles.json` are untouched.

## 4. Found outside the sub-classes

**Easter April 14, and leap April 13 (126 days, `validated-table`) — corrected.** Section Ո
(p608.043–059, image-checked): Vardavar July 21, «Միջոց ուտիքն երեք շաբաթ է», Third Sunday
August 4, «Չորրորդ … Բարեկենդան սուրբ Աստուածածնի պահոցն» August 11, fast from August 12.
`main` served the Council of Ephesus on August 3, the eve on August 4 and the fast from
August 5, then the eve and fast again a week later: an Easter-offset key (`EB`, band 5)
learned from Easter April 15–17 was applied. Fix: Easter-offset keys are not consulted for
an ordinary day between the Transfiguration and the Saturday before the eve
(`engine._easter_keys_apply`); the hinge keyspaces serve those days. Nothing else in
2001–2532 changes name or reading.

**Easter March 22 (32 days) — corrected.** The First Volume has Thaddeus on the Saturday of
Vardavar week (p517.016–017) and the Sons and Grandsons two Saturdays later (p518.029–032;
p558.030–031 «11. Շբ. … Որդւոց եւ Թոռանց սրբոյն Գրիգորի Լուսաւորչին»), all image-checked.
The mined pin windows began on July 5 and July 12, so with Vardavar on June 28 neither
Saturday could land; Thaddeus fell a week late and seven weekday saints slid one slot. The
windows are now stated from the source (`engine._PIN_WINDOWS_FROM_SOURCE`); the JSON is
unchanged. After the fix July 6–14 match p558.016–037 row by row.

## 5. Table of fixes

| Fix | Level | Rubric | Days |
|---|---|---|---|
| Borrowed Sundays and their Wed/Fri from one rule; `generative-continua` and its modal table retired | tier (`_tier_first_volume_summer_continua`) | p519.041–049, p459.074–076, p459.077–p460.051 | 343 served by the tier (164 newly) |
| Summer saints of Easter March 22/24 from the referred section | tier (`_generative_saint`) | p561.003–006, p562.050–053, p558.071 | 6 |
| Pin windows of the two summer Saturdays | rule (`_zone_saint_replay`) | p517.010–017, p518.029–032, p558.030 | 32 |
| Easter-offset keys not used for ordinary days after the Transfiguration | lookup (`_lookup`, `_movable_slot_entry`) | p608.043–059 | 126 |

## 6. Not fixed

- **Second-volume-cycle tier** (another agent's): Thursday of the fifth week for Easter
  March 22/24 serves Eugenius; the print has the virgin Eugenia (p558.061–063,
  image-checked).
- **Saint identities in unseen year-types.** Easter March 25 and 26: Saturday of the third
  week serves Anton; the print has Peter, Blaise and Absalom (p564.061–063, p567.023–025,
  image-checked). An OCR-based comparison of every section against the engine lists further
  mismatches in the validated table (Easter March 28 leap, March 29, March 30) and the
  cycle tier (March 27 leap, March 29, March 30, April 2, 3, 6, 7); those rows were not
  image-checked. Plan: one source-derived table of summer saint-weekdays per Second Volume
  section, with the leap notes applied.
- **Unused `EB` keys** (offsets 99–116) remain in `lectionary_data.json`; drop at the next
  table rebuild.
- Stale mentions of `generative-continua` remain in `CLAUDE.md`, `dev/certainty_audit.py`,
  `dev/compare_app.py`, `reports/certainty_2027.md` and `docs/sources/second_volume_index.md`.

## 7. Versification and print notes (recorded, not changed)

| Day | Engine | Print | Lines |
|---|---|---|---|
| Pattern Wed 3 | John 6.48-54 | John 6.48 «Ես եմ հացն կենաց» – v.55 «յաւուրն յետնում» | p460.043–045 |
| Pattern Fri 3 | John 6.64-71 | John 6.64 «Հոգին է կենդանարար» – v.72 «եւ մի էր յերկոտասանիցն» | p460.049–051 |
| Wed of the Assumption fast | 1 Cor 15.20-33 | 15.20 «Այլ արդ քրիստոս» – v.32 «բանք չարք» | p520.002–004 |
| Wed after the Transfiguration | 1 Cor 1.1-9 | 1.1 «Պօղոս կոչեցեալ» – v.6 «յիսուսի քրիստոսի» | p516.074–076 |
| Mon of the Assumption fast | 1 Cor 14.18-25 | «ԺԳ. 18. Գոհանամ զաստուծոյ. վ. 25. աստուած է ՚ի ձեզ»: print typo, ԺԳ for ԺԴ | p519.081–083 |

All image-checked. Also: p519.043 prints «հիներորդ» for հինգերորդ; p517.012's year-letter
is Զ in one OCR reading and Չ in two (read as Չ on the image, with some doubt).
