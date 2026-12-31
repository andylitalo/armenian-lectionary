# Verification: the pre-Lent weeks served straight from the First Volume

Branch `verify/prelent`. Two sub-classes of days were checked against the printed
Տօնացոյց (line ids are `p<page>.<line>` of the grabar-ocr line crops), over 2001–2532:

| Sub-class | Tier | Days | Before | After |
|---|---|--:|---|---|
| The pre-Lent cohort (Sargis, Atomians, Sukiasians, Voskians, Ghevondians) | `first-volume-cohort` | 2,465 | no `Confidence` | 2,371 `source-derived`, 94 `best-guess` (the 94 since served from the Second Volume's rows; see "Since built") |
| Winter continua (Fourth Sunday, borrowed Wednesdays/Fridays, Barekendan of the Catechumens) | `first-volume-continua` | 108 | `best-guess` | 108 `source-derived` |

No reading and no name changes on any day of 2001–2532. The per-case evidence, with the
Grabar as read on each line image and a full translation, is in
[`review-cases-verify-prelent.json`](review-cases-verify-prelent.json) (32 cases).
sacredtradition.am was used only as a test oracle.

## 1. The cohort

### Governing rubrics

- **p464.008–010** «Այլ եւ աստի մինչեւ ՚ի Բուն բարեկենդանն՝ թէպէտ դնին տօնք որպէս
  անշարժք, սակայն դու զտարեգիրն ՚ի ձեռաց մի թողուր։» — "From here until the Bun
  Barekendan, although the feasts are set down as immovable, do not let the year-letter
  out of your hands." The First Volume gives the order; the Second Volume section of the
  year may move a feast.
- **Preface, First (p555.026–033)** «զորս յիշէ այս Երկրորդ հատորս, գիտացիր զի փոփոխին
  այնպիսիքն յայնմ ամի … եւ զորս թողու եւ ոչ յիշէ, պարտիս ՚ի յառաջին հատորն տեսանել, եւ
  ըստ կարգին վարիլ» — what the Second Volume names is moved in that year; what it leaves
  out follows the First Volume in order.
- **Editors' note (p643.001–005)** «ուր միաւորեալ էին տօնք սրբոց, զատուցաք զայնս (- և)
  յաւելմամբ» — where saints' feasts were united, the editors separated them with an added
  "- և". So "A, — և B" in a section is two canons on one day.
- **Preface, Sixth (p556.021–030)**: grouped saints are named by the first only and all
  are to be kept by that canon. This is about companions inside one canon.

### The canons (First Volume pp.464–465), all read on the images

| Canon | Day | Lines | Readings as printed | Engine |
|---|---|---|---|---|
| Sargis | Sat E−64 | p464.011–025 | Առակ. Գ.13–17; Եսայ. ԽԱ.1–3; Եփես. Զ.10–17; Ղուկ. ԻԱ.10–19 | same |
| Atomians | Mon E−62 | p464.046–059 | Իմաս. Զ.12–21; Եսայ. ԺԸ.7–ԺԹ.7; բ.Կորն. Դ.10–Ե.5; Յովհ. ԺԶ.1–5 | same |
| Sukiasians | Tue E−61 | p464.060–073 | Առակ. ԻԲ.1–12; Եսայ. ԾԶ.6–7; Եբր. ԺԱ.32–40; Ղուկ. ԺԲ.4–8 | same |
| Voskians | Thu E−59 | p464.081–092 | Առակ. ԻԴ.1–12; Երեմ. Լ.18–22; բ.Տիմ. Գ.10–12; Մատթ. Ե.1–12 | same |
| Mark, Pionius… | Mon E−55 | p465.030–041 | Զաքար. Ը.1–3; Հռոմ. Ը.28–39; Յովհ. ԺԵ.17–21 | same (validated table) |
| Ghevondians | Tue E−54 | p465.042–057 | Իմաս. Ե.16–23; Եսայ. ԼԵ.1–2; Եսայ. ԿԱ.6–7; ա.Պետր. Ա.3–9; Ղուկ. ԺԲ.4–10 | same |
| Vardanank | Thu E−52 | p465.065–080 | Իմաս. Գ.1–8; Եսայ. ԽԹ.8–9; Եբր. ԺԲ.1–7; Ղուկ. Զ.20–26 | validated table (not this tier) |

Verdict: every reading the tier serves is the print's, with the print's verse numbers.

### Placement: all 36 Second Volume sections

The section for the pre-Lent window is fixed by the civil date of Easter−70 (Jan 11 = Ա …
Feb 15 = Ք; in a leap year January and February follow the next letter). Բ and Ք never
occur in 2001–2532. Each section's rows from the Catechumens' Barekendan to the Bun
Barekendan were read; the rows quoted in the cases file were read on the images, the
sections with no deviation (Զ, Է, Թ–Ծ, Հ, Ղ, Յ, Շ, Չ, Ռ, Վ, Տ, Ց, Ք) in the transcription
only.

| Section | What it prints for the cohort | Lines | Engine | Verdict |
|---|---|---|---|---|
| Ա, (Բ), Գ | John the Forerunner on Sargis's Saturday; Monday «Սարգսի … - և Ատոմեանց զօրավարացն» | p557.021–029, p560.034–041, p562.011–018 | same; Sargis's readings | confirmed (11 days) |
| **Դ** | Jan 20 Sat John; Jan 22 Mon «Սարգսի … - և Ատոմեանց» | p564.023–030 | Sargis on Sat Jan 20, Atomians alone Monday, **John on no day** | **error, planned** (24 days) |
| Ե–Է, Թ–Ծ, Հ, Ղ, Յ, Շ, Չ, Ռ, Վ–Փ | nothing against the cohort days | — | First Volume order | confirmed |
| **Ը** | «28. Բշ. Ատովմեանց, - և Թէոդորոսի զինաւորին» (Feb 14 on Theodore's Saturday) | p573.049–050 | Atomians alone; **Theodore on no day** | **error, planned** (18 days) |
| Կ | 150 Fathers moved to the Saturday before the Barekendan | p588.043–048 | same (validated table) | confirmed, not this tier |
| **Ձ** | «4. Բշ. Ատոմեանց … - և Մարկոսի …։ 11. Բշ. Վարդանանց զօրավարացն։ 14. Եշ. Տեառնընդառաջ» | p593.010–014 | Mark on Feb 11, Atomians alone Feb 4, **Vardanank on no day** | **error, planned** (30 days) |
| Ճ | «6. Բշ. Ատովմեանց. - և Մարկոսի …։ 13. Բշ. Ղեւոնդեանց։ 14. Գշ. Տեառնընդառաջ» | p597.046–050 | same | confirmed |
| Մ | «7. Բշ. Ատովմեանց, - և Մարկոսի …։ 14. Բշ. Տեառնընդառաջ» | p599.042–044 | same | confirmed |
| Ն | Sahak moved off Feb 14 | p603.064–071 | same (validated table) | confirmed, not this tier |
| **Ո** | «12. Գշ. Սուքիասանց. - և Ոսկեանց քահանայիցն։ 14. Եշ. Տեառնընդառաջ» | p608.018–020 | Sukiasians alone; **Voskians on no day** | **error, planned** (19 days) |
| Պ | «13. Բշ. Ատովմեանց. - և Սուքիասանց։ 14. Գշ. Տեառնընդառաջ» | p613.004–005 | same (validated table; the Presentation-eve class) | confirmed, not this tier |
| Ջ | «14. Բշ. Տեառնընդառաջ։ 15. Գշ. Ատովմեանց, - և Սուքիասանց։ Հարց գկ. Զինուորութիւնք» | p615.032–035 | same; Atomians' readings | confirmed (18 days) |
| **Ս** | «14. Շբ. Տեառնընդառաջ … 16. Բշ. Ատովմեանց զօրավարացն. - և Սարգսի եւ որդւոյն, եւայլն» | p619.062–065 | names Sargis first, Sargis's readings | **needs decision** (18 days) |

### Since built (branch `build/tier`)

The 94 days below, and the Vardanank's Monday in Ձ, are now served from the printed rows
themselves: the laydown (`second_volume_laydown.tsv`) holds each row with its line ids and
`_tier_second_volume_row` serves it above this tier, as `Source: second-volume-cycle`,
`Confidence: source-derived`. Դ: John the Forerunner on January 20, Sargis with the
Atomians on the 22nd. Ը: the Atomians with Theodore. Ձ: the Atomians with Mark on February
4, the Vardanank on the 11th. Ո: the Sukiasians with the Voskians. Ս: the Atomians named
first, and their readings (IR-2). The readings are the first-named canon's on every joint
day. Details and counts: `verification-verify-second-volume.md`, sections 6.3 and 6.4.
`_prelent_cohort_confidence` is unchanged and is reached on these days only where the
laydown artifact is absent. The sections "Confidence, as built" and "Errors found, not
built" are kept as the record of this branch.

### Confidence, as built

`_prelent_cohort_confidence(d)` returns `source-derived` except on the days a section sets
out differently from what the engine serves, which stay `best-guess` until the plans below
are built:

| Year type | Days marked `best-guess` | Count | First year |
|---|---|--:|---|
| Դ | Sat E−64, Mon E−62 | 24 | 2035 |
| Ը | Mon E−62 | 18 | 2032 |
| Ձ | Mon E−62 | 15 | 2064 |
| Ո | Tue E−61 | 19 | 2036 |
| Ս | Mon E−62 | 18 | 2060 |

None falls in 2001–2027.

### Errors found, not built

1. **Դ — John the Forerunner on Jan 20.** The engine's displaced-John rule is
   `eve < Jan 14 <= end of fast`; Դ's Barekendan is Jan 14 itself and the section still
   prints John on the Saturday. Changing `<` to `<=` in `_john_forerunner_date` alone was
   tried and reverted: Sargis moved to Monday, but Saturday was then served Sargis again by
   the validated table's Easter−64 row. The withholding of that coordinate is on branch
   `verify/presentation-eve` (`_john_forerunner_displaced_by_fast` in `coords_for`).
   **Plan:** after that branch merges, change the comparison to `eve <= jan14 <= fast_end`
   in `_john_forerunner_date` and `_john_forerunner_displaced_by_fast`, test 2035-01-20
   (John) and 2035-01-22 (Sargis — Atomians), drop the Դ clause from
   `_prelent_cohort_confidence`. No rebuild of `lectionary_data.json`.
2. **Ը — Theodore.** In `_prelent_cohort_layout`, when Feb 14 = Easter−43, add Theodore
   (`theodore_the_tyron`) to the label of the Easter−62 day.
3. **Ձ — Vardanank.** When Feb 14 = Easter−52, lay the Vardanank (`vartan_the_general`) on
   Easter−55 with their own proper (p465.073–080), above the validated table's Mark row,
   and keep Mark's name on the Atomians' Monday. Overrides validated `E:-55` in 15 years;
   no table rebuild.
4. **Ո — Voskians.** When Feb 14 = Easter−59, add the Voskians to the label of the
   Easter−61 day.
5. **Ս — order of names.** The print names the Atomians first. Decision needed: follow
   that order (and then read the Atomians' proper), or keep Sargis first.

Items 2–5 are keyed on the Easter offset of Feb 14, i.e. on the year type, not on dates.
None was built because each depends on the question below, and item 3 overrides a
validated coordinate.

### Open question: whose proper on a two-canon day

Searched both volumes and the preface (pp.553–556) for միասին, երկու տօն, հանդիպի, պատահի,
միաւոր-, զատուց-. **No rubric says whose readings are read when a section gives one day to
two canons.** The nearest texts: p643.001–005 (the "- և" marks united feasts), p556.021–030
(companions inside one canon), p527.048–052 (one of two feasts is kept, per the
year-letter — an either/or). Two hymn hints: Ջ prescribes the first-named canon's Harts
(p615.034, the Atomians' «Զինուորութիւնք», p464.047–048); Դ prescribes the second-named
canon's Mankunk (p564.030, the Atomians' «Աղաչեմք», p464.048–049), though that Monday is
the Atomians' own day. sacredtradition.am reads the first-named canon only on every joint
day it has (2008-01-21, 2022-02-15, 2012-02-06, 2023-02-06, 2006/2017-02-13).
Recommendation: first-named canon's proper, second canon named only.

## 2. Winter continua

### Governing rubrics

- **p459.071–076** «Աստի մինչեւ ՚ի յԱռաջաւորի բարեկենդանն՝ միշտ ՚ի տարեգիրն տեսցես
  զմիջոցիդ որքանութիւնն … Նոյնպէս զկիւրակէսն, զչորեքշաբաթս և զուրբաթսն դոցա … գիր
  տարւոյն ցուցանէ քեզ» — the interval's length and its Sundays, Wednesdays and Fridays are
  the year-letter's to state.
- **p460.052–054** «Եթէ աստ ըստ ցուցանելոյ տարեգրոյն Չորրորդ կիւրակէ հարկաւորեսցի, տես
  զկնի Վարդավառի երկրորդ կիւրակէն. բայց զՀարցն ՚ի տարեգիրն տես։» — a Fourth Sunday is
  the second Sunday after Vardavar.
- **Second Volume** Ր p627.036–038, Ց p630.035–038, Ւ p633.009–012, Փ p635.056–059:
  «Զ՚ի ներքոյ եդեալսդ յԱռաջին հատորն տես զկնի Վարդավառին. բայց զհարցսն և զձայնսն աստ
  տեսցես» — "see those set down below in the First Volume after Vardavar; but see the
  Harts and the tones here"; one-week form in Պ p612.061–063, Ռ p617.038–040,
  Ս p619.050–052, Վ p622.043–045.
- **p519.041–049**: the reverse bridge after Vardavar.

### What is served, and the position rule

| Easter offset | Position | Lines | Readings | Year types | Days |
|--:|---|---|---|---|--:|
| −79 | Friday of the borrowed Cyprian week | p518.023–028 | ա.Կորն. Ե.9–Զ.10; Մատթ. ԺԸ.23–35 | Ւ, Փ | 14 |
| −77 | Fourth Sunday | p517.037–047 | Եսայ. Գ.16–Դ.1; ա.Կորն. Ա.25–30; Մատթ. ԺԸ.10–14 | Ր, Ց, Ւ, Փ | 31 |
| −74 | Wednesday of the borrowed Maccabees week | p519.017–023 | ա.Կորն. Է.25–35; Մատթ. ԺԹ.13–26 | Ւ, Փ | 14 |
| −72 | Friday of the borrowed Maccabees week | p519.035–040 | ա.Կորն. ԺԱ.1–16; Մարկ. Ա.35–45 | Ջ, Ւ, Փ | 32 |
| −70 | Barekendan of the Catechumens | p462.038–049 | Եսայ. ԿԱ.10–ԿԲ.9; բ.Տիմ. Բ.15–26; Յովհ. Զ.15–21 | Ր, Ց | 17 |

All five canons were read on the images and match the engine. The table was keyed on the
Easter offset alone; it now also requires that the winter count the number of Sundays that
makes the offset this position (`_winter_sundays`) and that a Wednesday/Friday be at least
the fourth of its kind since the octave, i.e. past the three of pp.459–460. That removed
an accidental applicability on days the validated table serves (the tier-ladder pin moved
from 2001-01-26 to 2001-02-04 for that reason) and changed no served day.

Verdict: promoted to `source-derived`.

One thing the print does not settle, outside what this tier serves: whether a borrowed
week's Wednesday/Friday yields to a still-unread "Third Wednesday/Friday" of p.460.
sacredtradition.am reads the unread one first (e.g. 2011-02-02 and 2022-02-02: 2 Timothy
2.20–26, John 6.48–54, in the Cyprian and Maccabees weeks); a literal reading of "see the
week below after Vardavar" would give that week's own Wednesday. Those days are the
validated table's and are left as they are. The maintainer adopted the unread-first reading
as inferred rule [IR-34](inferred-rules.md#ir-34), 2026-12-30.

## 3. Versification and print errors recorded (none changed)

| Where | Engine | sacredtradition | Print (incipit — explicit) | Lines |
|---|---|---|---|---|
| Atomians | Wisdom 6.12-21 | 6.11-20 | Իմաս. Զ.12 «Արդ՝ ցանկացարուք» — 21 «տանի յարքայութիւն» | p464.051–052 |
| Atomians | John 16.1-5 | 16.1-4 | Յովհ. ԺԶ.1 «Զայս խօսեցայ ընդ ձեզ» — 5 «քանզի ընդ ձեզ էի» | p464.058–059 |
| Sukiasians | Luke 12.4-8 | 12.4-9 | Ղուկ. ԺԲ.4 «Բայց ձեզ ասեմ» — 8 «հրեշտակաց աստուծոյ» (v.8 and v.9 both end so) | p464.071–073 |
| Ghevondians | Wisdom 5.16-23 | 5.15-22 | Իմաս. Ե.16 «Բայց արդարք» — 23 «ողողեսցեն անխնայ» | p465.048–050 |
| Fri E−58 | 2 Timothy 4.9-22 | 4.9-22 | «բ. Տիմ. Դ. 8. Փութասջիր գալ. վ. 22» — the print's 8 is a Zohrab-type division, not a typo (`tonatsooyts-errata.md` §4; the Wednesday before ends Դ.8, p464.076–078) | p465.002–003 |
| Bun Barekendan | Romans 13.11-14.26 | 13.11-14.26 | Հռոմ. ԺԳ.11 «Եւ զայս գիտասջիք» — ԺԴ.25 «փառք յաւիտեանս ամէն» | p466.063–065 |
| 150 Fathers | Ezekiel 3.16-19 | 3.16-19 | «Եզեկ. Դ. 16 … վ. 19 ապրեցուսցես» — **print typo**, Դ for Գ: the same pericope is printed «Եզեկ. Գ. 16» at p519.057–058 | p466.001–002 |
| Third Friday (new) | John 6.64-71 | 6.64-71 | Յովհ. Զ.64 «Հոգին է կենդանարար» — 72 «եւ մի էր յերկոտասանիցն» | p460.049–051 |

The engine numbers the Atomians' and Ghevondians' Wisdom readings and John 16 the print's
way in the cohort tier and sacredtradition's way where the validated table serves the same
canon (2006-02-13, 2023-02-13).

Other print slips: p573.049 «28. Բշ.» for 26; p564.033 «14. Եշ.» for a Wednesday.
Transcription errors (grabar-ocr not edited): p465.049 «ողոդեսցեն» → «ողողեսցեն»;
p633.009 «Զի ներքոյ» → «Զ՚ի ներքոյ».

## 4. Fixes on this branch

| Change | Where | Rubric | Effect |
|---|---|---|---|
| `first-volume-cohort` states its confidence | `_prelent_cohort_confidence`, `_tier_prelent_cohort` | p464.008–010; the section rows above | 2,371 days `source-derived`, 94 `best-guess` |
| Winter continua stated as a position rule and promoted | `_FV_WINTER_CONTINUA`, `_winter_sundays`, `_first_volume_continua`, `_tier_first_volume_winter_continua` | p460.052–054; p633.009–012 and parallels | 108 days `source-derived`; no served day changes |
| Tests | `tests/test_prelent_verification.py` (new), `tests/test_tier_ladder.py` (one pin's date), `tests/test_regression.py` (asserts the promoted confidence) | | |

The validated table was not rebuilt on this branch and none of the plans needs it rebuilt.
`docs/sources/tonatsooyts-prelent-cohort.md` was written from the older OCR and is left as
it is; where it differs, this document and the cases file are the later reading.
