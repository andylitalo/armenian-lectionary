# Verification: the winter fixed-feast collisions (Jan 13, Feb 13, Feb 14)

Source: Տօնացոյց, Jerusalem 1915. Line ids (`p463.003`) are those of the grabar-ocr
book-wide transcription; "image" means the line crop was opened and the print read directly.
Counts are over 2001–2532 (532 years). "Offset" is the day's distance from Gregorian Easter.

Year types: the Second Volume has one calendar per taregir (Ա = Easter Mar 22 … Փ = Apr 25,
35 letters, plus the leap-only Ք). A leap year uses the next letter's January–February, so
everything here is keyed by Easter offset, which is the same thing: Feb 13 at Easter−(37+i)
is the i-th letter's February; Jan 13 is 31 days earlier.

| Position | Occurs in 2001–2532 | Occurs 1583–3000 |
|---|---|---|
| Feb 13 at −37 … −71 (Ա … Փ) | all but −38 | all (−38: 1845, 1913, 2600, 2972) |
| Feb 13 at −72 (Ք: leap year, Easter Apr 25) | never | never |
| Jan 13 at −68 (Ա) | 4 years (2285, 2353, 2437, 2505) | yes |
| Jan 13 at −69 (Բ) | never | 1845, 1913, 2600, 2972 |
| Jan 13 at −70 (Գ) | 7 years (2008, 2160, 2228, …) | yes |
| Jan 13 at −71, −72 (Դ, Ե) | 5 and 15 years | yes |

## Warrant for using the Second Volume

- p555.003–040 (preface, "First"): the Second Volume is «քանոն եւ կառավարիչ» of the First;
  a feast it names is one that moves that year, what it omits follows the First Volume.
- p464.008–010: «աստի մինչեւ ՚ի Բուն բարեկենդանն՝ թէպէտ դնին տօնք որպէս անշարժք, սակայն դու
  զտարեգիրն ՚ի ձեռաց մի թողուր» — from here to the Great Barekendan the feasts are set down
  as if fixed, "but do not let the taregir out of your hands".
- p466.075–080: everything from there to Pentecost is fixed to its weekday «բաց ՚ի
  Տեառնընդառաջէն եւ յԱւետեաց տօնէն» — except the Presentation and the Annunciation.

---

## 1. February 13 — the eve of the Presentation

### Rubric

- p462.052–056 (images .055, .056): «Իսկ զտօն Քառասնօրեայ Գալստեանն քրիստոսի ՚ի տաճարն աստ
  եդաք, որ ասի Տեառնընդառաջ, եւ կատարի միշտ ՚ի փետրուարի 14. զոր պարտիս այսպէս առնել։ Ի
  փետրուարի 13 աւուր. յերեկոյին…» — the feast "is always kept on February 14 … On the 13th
  day of February, in the evening…".
- Eve readings, p462.071–082 (images .071–.079, .081, .082): Lev ԺԲ 6–8; Prov Ը 22–«վ. 24»
  (explicit «որ զճանապարհս իմ պահիցէ» = v.34: a print typo, already in TYPOS.md); Ezek ԽԴ
  1–2; Mal Գ 1–4; Gal Գ 24–29; Luke Բ 22–40.
- p463.001–009 (image .003): «Իսկ եթէ ՚ի յառաջաւորի պահոցն հանդիպի, եւ կամ թէ ՚ի մեծի
  պահոցն, ՚ի փետրուարի 13 ին, ՚ի Ճաշու ժամուն՝ զերիս Ողորմեայսն ըստ կարգի աւուրն ասասցեն.
  եւ զաւուր Գիրքն ընթեռնուցուն. ասասցեն զՀոգւոցն, եւ արձակեսցին. թողլով զԽոնարհեցոն եւ
  զԱպրեցոն։ Ապա յերեկոյին Խոնարհեցո եւ Ապրեցո եւ այլն ըստ վերոյգրեալ խրատուն» — "If it
  falls in the Fast of the Catechumens or in the Great Fast, on February 13 at the Midday
  hour let them say the three 'Have mercy' in the order of the day and read the day's
  Books … then in the evening … the rest as instructed above."

So: **the day's own readings, in their own order, then the six eve readings.** Nothing is
dropped from either. The day's own observance is the First Volume's for the movable day,
unless the Second Volume names another on Feb 13.

### Every position

"Base" is what the engine serves before the eve block; all 35 served positions end with the
six eve readings in order (tested). V = validated-table, S = first-volume-composite.

| Offset | Type | Second Volume, Feb 13 / 14 | Engine base | n | Tier | Verdict |
|---|---|---|---|---|---|---|
| −37 | Ա | p557.038 (14 Sat, fast) | Friday, 12th day of Lent | 4 | S | confirmed |
| −38 | Բ | p560.048 | Thursday of Lent | 0 | S | confirmed |
| −39 | Գ | p562.028 | Wednesday of Lent | 7 | S | confirmed |
| −40 | Դ | p564.033 | Tuesday of Lent | 12 | S | confirmed |
| −41 | Ե | p566.069 | Monday of Lent | 15 | S | confirmed |
| −42 | Զ | p569.007 | 2nd Sunday of Lent | 11 | S | confirmed |
| −43 | Է | p571.022 | St. Theodore (Sat) | 15 | S | confirmed |
| −44 | Ը | p573.054 | Friday of Lent | 18 | S | confirmed |
| −45 | Թ | p575.076 | Thursday of Lent | 19 | S | confirmed |
| −46 | Ժ | p578.003 | Wednesday of Lent | 20 | V | confirmed |
| −47 | Ի | p580.025 | Tuesday of Lent | 16 | V | confirmed |
| −48 | Լ | p582.039 | 1st Monday of Lent | 14 | S | confirmed |
| −49 | Խ | p584.038–039 | Bun Barekendan (Sun) | 19 | S | confirmed |
| −50 | Ծ | p586.064 | 150 Fathers (Sat) | 21 | V | confirmed |
| −51 | Կ | p588.050 | Friday | 20 | V | confirmed |
| −52 | Հ | p591.009 | Vardanank (Thu) | 17 | S | confirmed |
| −53 | Ձ | p593.013–014 | Wednesday | 15 | S | confirmed |
| −54 | Ղ | p595.032 | Ghevondians (Tue) | 16 | S | confirmed |
| −55 | Ճ | **p597.049 «13. Բշ. Ղեւոնդեանց»** (image) | Ghevondians, moved from Tue | 19 | V | **corrected** (eve block was cut to 1 reading) |
| −56 | Մ | p599.042–044 | Sunday | 18 | S | confirmed |
| −57 | Յ | p602.001 | Sahak (Sat) | 19 | S | confirmed |
| −58 | Ն | p603.071 | Friday | 16 | V | confirmed |
| −59 | Շ | p606.023 | Voskians (Thu) | 14 | S | confirmed |
| −60 | Ո | p608.018–020 | Wednesday | 19 | S | confirmed |
| −61 | Չ | p610.055 | Sukiasians (Tue) | 22 | S | confirmed |
| −62 | Պ | **p613.004 «13. Բշ. Ատովմեանց. - և Սուքիասանց»** (image) | Atomians (+ Sukiasians, name only) | 21 | V | confirmed |
| −63 | Ջ | p615.030–035 | Sunday | 18 | S | confirmed |
| −64 | Ռ | p617.051 | Sargis (Sat) | 16 | S | confirmed |
| −65 | Ս | p619.062–065 | Jonah (Fri of the fast) | 18 | S | confirmed |
| −66 | Վ | **p622.060 «13. Եշ. ԴԿ. Յիշատակ Յովնանու մարգարէին»** (image) | Jonah, moved from Fri | 25 | V | confirmed |
| −67 | Տ | p625.011 | none («ընթերցմունք ոչ գոն», p463.083, image) | 17 | S | confirmed |
| −68 | Ր | p628.008 | none | 9 | S | confirmed |
| −69 | Ց | p630.067–070 | none | 8 | S | confirmed |
| −70 | Ւ | p633.037–040 | Barekendan of the Catechumens (Sun) | 9 | S | confirmed |
| −71 | Փ | **p636.015–016 «13. Շբ. ԲՁ. Թադէոսի առաքելոյն եւ Սանդխտոյ կուսին»** (image .015) | Thaddeus & Sandukht | 5 | S | **corrected** (was withheld) |
| −72 | Ք | p639.029–039: Feb 13 (Fri) not printed | ferial | 0 | — | never occurs; not encoded |

Totals: 158 validated-table, 374 first-volume-composite, 0 withheld.

Proper of Thaddeus and Sandukht, First Volume p517.016–034 (images .026–.031, .033, .034):
Wisdom Ա 1–7; Jer ԺԶ 16–21; 1 Cor ԺԲ 28–ԺԳ 10; Luke Թ 1–6 — identical to the engine's
`saint_readings.json` entry `thaddeus_apostle_of`.

### Verdict

Confirmed. The engine's composition (base ++ eve block) is the canon's, so the tier is
promoted from `generative-composite`/best-guess to `first-volume-composite`/source-derived.
It is not promoted to *validated*: that word means cross-year agreement with the cache, and
these offsets were seen at most once.

Against the 2001–2026 cache the rule matches on every Feb 13 except the Ghevondian years
(2007 at −54; 2012 and 2023 at −55), where sacredtradition.am prints only «Leviticus 12.6-8»
after the Ghevondians' five readings. The book describes no one-reading eve, so the cache
record is completed on read (`dev/source_corrections.py`,
`PRESENTATION_EVE_TRUNCATED`) and the validated `PrLE 02-13:-55` entry now carries all six.
**This is the one validated entry changed; the maintainer should confirm it.**

Not settled from the source: at −62 the Second Volume adds the Sukiasians to the Atomians'
Monday; neither volume says whose proper is read. The engine (and the cache, 2006 and 2017)
read the Atomians'.

---

## 2. February 14 — the Presentation

- Night vigil, four Gospels, p463.021–041: Matt Ե 17–20; Mark ԺԳ 32–37; Luke ԺԲ 49–59; John
  Ա 1–17.
- p463.051–053: «ընթեռնուցուն զերեկոյեան գիրքն եւ զաւետարանն» — the eve's readings again.
- Midday, p463.059–067: Isa ԻԴ 21–ԻԵ 8; Acts «Ե. 47 … վ. 50» (image .062 prints Ե; the
  incipit «Նաեւ սողոմոն» is Acts 7:47 — print typo for Է); Gal Դ 1–7; Luke Բ 41–52.
- p463.045–047: «եթէ ՚ի կիւրակէի հանդիպի, Իւղաբերից աւետարան կարդա» — on a Sunday, read the
  Myrrhbearers' Gospel (after «Հարց», at the morning office by IR-13; Constantinople 2021
  reads it at night).
- p463.073–075: in the fast, those who wish to feast may, with fruit only.

The validated table holds the same 14 readings (4 + 6 + 4) for every offset −36 … −70,
all 532 years; the cache agrees on all 26. The canon gives the feast its full office
whatever day it meets and prints no reading of the displaced day. The engine serves the
14 alone on every weekday; on a Sunday it keeps the Sunday's readings with the feast's
(inferred rules IR-7 and IR-10, below). The Sunday
Myrrhbearers' Gospel is a Matins Gospel the engine serves only where the print cites it:
from 3.0.0, on the Bun Barekendan (Matthew 27.57–61, p466.045–047), after the feast's four
night Gospels (`unresolved-conflicts.md` §11).

**On a day with readings of its own (checked 2026-12-11; decided 2026-12-13 and
2026-12-15).** The print gives the feast the Midday and never says in so many words that
the day's own readings are dropped. What it does say points towards the feast alone:

- The canon has a sentence that keeps the day's Book, and it is for February 13 only: «Իսկ
  եթէ ՚ի յառաջաւորի պահոցն հանդիպի, եւ կամ թէ ՚ի մեծի պահոցն, ՚ի փետրուարի 13 ին, ՚ի
  Ճաշու ժամուն … զաւուր Գիրքն ընթեռնուցուն» (p463.001–009), "if it falls in the Fast of
  the Catechumens or in Great Lent, on February 13 at the Midday hour … let them read the
  day's Book". For the 14th the canon foresees the same fasts (p463.073–075, fruit after the
  dismissal) and gives the Midday the feast's four with no such clause (p463.056–068). The
  Birth and the Conception of the Virgin, by contrast, close their Midday with «Եւ ապա
  զաւուր գիրքն կարդա» (p527.084–086, p546.015–017).
- The day of the Presentation is one of those "kept as a Sunday": «Խրատ վասն կիւրակէ
  պահելոյ աւուրց … Տեառնընդառաջի եւ Աւագ հինգշաբաթի աւուրքն» (p551.007–013). Where it
  falls in a fast, the canon allows only that "if they wish to make merry, let them be
  satisfied with fruit" after the dismissal (p463.073–075).
- The Second Volume moves what Feb 14 displaces (table above): Jonah's Friday to Thursday
  the 13th (−65), the saints of the Saturdays and of the pre-Lent Mondays, Tuesdays and
  Thursdays to other days. For a plain Friday it prints the feast alone («14. Ուր. ԳՁ.
  Տեառնընդառաջ», p575.076; «14. Ուր. Տեառնընդառաջ», p591.009, p606.023).

None of them says in so many words that a Wednesday's or Friday's pair after the
Theophany octave (e.g. Friday 2020-02-14: 2 Timothy 4.9–22, John 7.14–23,
p464.093–p465.006), a Lenten weekday's Midday readings or a Sunday's readings are dropped.

**Weekdays: the feast alone** (maintainer, 2026-12-15), on the agreement of the sources
other than Antelias. The Armenian Liturgical Companion serves the feast alone on every
weekday February 14 with readings of its own in 2001–2027 (2001, 2002, 2005, 2007, 2008,
2013, 2018, 2020, 2024) and marks the day "fast lifted"; sacredtradition.am serves the
feast alone on all of them; on 2020-02-14, the only such day a calendar to hand prints,
Etchmiadzin prints the feast's four alone. Antelias lists the Friday's 2 Timothy 4.9–22
and John 7.14–23 before the feast's four; its practice is recorded as an open question
(`unresolved-conflicts.md` §3–4). The other calendar years do not bear on it: 2022 and
2023 fall on a Monday and a Tuesday whose saints the Second Volume moves (the Atomians,
−62; the Ghevondians, −54), and on 2025-02-14, the Friday of the Fast of the Catechumens,
Jonah's reading had already moved to the 13th. See `docs/verification/oratsoyts.md` §5.4.

**Sundays: the Sunday's readings kept.** Under the maintainer's stance (2026-12-13): "I'd
rather err on the side of keeping readings than omitting them if it's not clear, and note
these as future work needing more research." IR-7 keeps the Barekendan Sundays' readings
and IR-10 the Sundays after the Nativity and the Second Sunday of Lent: each Sunday's
Midday after the feast's readings. A Sunday's morning-office Gospel is not read, since the
feast's morning office reads the evening's Book and Gospel (p463.051–053; maintainer,
2026-12-16).

What the Second Volume does with the observance Feb 14 displaces (engine checked per type):

| Feb 14 at | Type | Second Volume | Engine | n |
|---|---|---|---|---|
| −50 Sat | Կ | 150 Fathers → Jan 24 (p588.043) | agrees | 20 |
| −54 Tue | Ճ | Ghevondians → Feb 13; Feb 6 Atom + Mark/Pion | agrees | 19 |
| −55 Mon | Մ | Mark/Pion → Feb 7 with Atom (p599.042) | agrees | 18 |
| −57 Sat | Ն | Sahak → Jan 31 «Զի յաւուր տօնի սորա Տեառնընդառաջ է» (p603.064–066) | agrees | 16 |
| −61 Tue | Պ | Sukiasians → Mon Feb 13 with the Atomians (p613.004) | agrees | 21 |
| −62 Mon | Ջ | Atomians → Tue Feb 15 with the Sukiasians (p615.035) | agrees | 18 |
| −64 Sat | Ս | Sargis → Mon Feb 16 with Atom (p619.064–065, image .064) | name agrees | 18 |
| −65 Fri | Վ | Jonah → Thu Feb 13 | agrees | 25 |
| **−43 Sat** | Ը | **Theodore → with the Atomians, p573.049–050 «28. Բշ. Ատովմեանց, - և Թէոդորոսի զինաւորին»** (image; "28" is a print typo for 26, the Monday) | **Theodore dropped** | 18 |
| **−52 Thu** | Ձ | **Vardanank → Mon Feb 11 (p593.013, image); Mark/Pion → Feb 4 with Atom (p593.010–012, image .010)** | **Vardanank dropped; Feb 11 serves Mark/Pion (validated-table)** | 15 |
| **−59 Thu** | Ո | **Voskians → Tue Feb 12 with the Sukiasians (p608.018–019, image .018)** | **Voskians dropped** | 19 |

The last three are engine errors in year types the cache never saw. They are **not fixed**
here: see "Not fixed" below.

---

## 3. January 13 — the eighth day of the Nativity

### Rubric

- Octave day proper, p459.044–067 (images .063, .066): Luke Բ 8–14, 15–20; Luke Գ 1–Դ 13;
  Col Բ 8–15; Luke Բ 21 — the engine's `PnOct` entry.
- p463.076–085: in the Fast of the Catechumens «տօնք ոչ գոն … ընթերցմունք ոչ գոն».
- p464.003–008 (images .004, .005 — the letters are **Ա** and **Բ**): «յորժամ գիր տարւոյն Ա
  լինիցի, ութօրեակ Ծննդեան Քրիստոսի զերկու օրն ՚ի պահոցս առնու, եւ թէ Բ լինիցի գիր տարւոյն
  զմի օր առնու ՚ի պահոցս, յորս թէպէտ պաշտամամբ և պատարագօք Ծննդեան տօն կատարին. բայց պահք են
  անլուծանելի» — "when the year letter is Ա the octave of the Nativity takes two days of
  this fast, and if Բ one day; on them the feast of the Nativity is kept with office and
  Liturgies, but the fast is not broken."

### Every position

| Offset | Type | Second Volume | Engine before | Engine now | n | Verdict |
|---|---|---|---|---|---|---|
| −72 Fri | Ե | p566.058 «13. Ուր. Ութերորդ օր Ծննդեան, եւ Թլփատութիւն» (image) | "Friday Fast", 1 Tim 4.1-12; John 2.23-3.12 | octave proper | 15 | **corrected** |
| −71 Sat | Դ | p564.017 (image) | octave proper | same | 5 | confirmed |
| −70 Sun | Գ | p562.006–008 «13. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոց։ Ը. օր Ծննդեան եւ Թլփատութիւն» (images .006, .007) | octave ++ Barekendan Sunday, best-guess | same | 7 | **cannot be settled** |
| −69 Mon | Բ | p560.029–031 «13. Բշ. ԱԿ. Պահք Առաջաւորին, — Տօն Ծննդեան եւ ութօրեայ Թըլփատութեան» (images .029, .030) | fast day, no readings | octave proper | 0 | **corrected** |
| −68 Tue | Ա | p557.013–014 «13. Գշ. ԲՁ. պահոց։ Ութերորդ օր Ծննդեան Քրիստոսի» (image .013) | fast day, no readings, "validated" | octave proper | 4 | **corrected** |
| ≤ −73 | Զ … | e.g. p568.074, p571.007 | octave proper | same | 501 | confirmed |

Fix: `coords_for` withholds the Easter-anchored keys (`E`, `EB`) on Jan 13 whenever it
emits `PnOct`, so the octave day is not outranked. In type Ա, Jan 12 (the seventh day, in
the fast) was already served correctly (p557.011, image).

−70 cannot be settled: the book names both the Sunday Barekendan and the octave day and
prints no rule for which Midday is read. The cache (2008) reads Luke 2.8-14, 2.15-20,
3.1-4.13, then the Barekendan's three, omitting Col 2.8-15 and Luke 2.21; the engine's
superset stays `generative-composite`/best-guess. The same open question covers the Sunday
of Jan 11 (Ա) and Jan 12 (Բ), where the engine serves the sixth/seventh day's proper alone.
(Since settled by inferred rule IR-4 (iii), both sets whole, the octave day's first: January 13
from 2026-12-09, January 11 in type Ա from 2026-12-23, January 12 in type Բ from 2026-12-30;
January 12 at −70 does not occur in 1924–2532.)

### John the Forerunner, moved out of the fast

| Type | Second Volume | Engine before | Engine now | n |
|---|---|---|---|---|
| Ա | p557.021 «17. Շբ. ԴՁ. Տօն ծննդեան սրբոյն Յովհաննու Կարապետին» (image) | Sts. Peter, Blaise, Absalom (validated-table) | John (validated-composite) | 4 |
| Բ | p560.034 «18. Շբ. ԴՁ. Սրբոյն Յովհաննու Կարապետին» (image) | Hermit St. Anton | John | 0 |
| Գ | p562.011 «19. Շբ.» (transcription) | John | John | 7 |

Fix: `coords_for` withholds the anchored keys on that Saturday so `_tier_john_forerunner`
serves it; previously the generic Advent-count key outranked the tier in types Ա and Բ.

---

## Fixes

| # | What | Level | Rubric | Days (2001–2532) |
|---|---|---|---|---|
| 1 | Feb 13 rule is source-derived (`first-volume-composite`) | tier | p462.056–p463.009 | 369 relabelled, readings unchanged |
| 2 | Feb 13 at Easter−71 served: Thaddeus & Sandukht ++ eve | rule + Second Volume table | p636.015; p517.016–034 | 5 formerly withheld |
| 3 | Second Volume's Feb 13 observances stated in the rule (−55, −66, −71), tested against the validated entries | rule | p597.049, p622.060 | 0 (cross-check) |
| 4 | Eve block completed on the Ghevondians' Monday | source correction + table rebuild | p462.071–082 | 19 (`PrLE 02-13:-55`) |
| 5 | Jan 13 octave outranks the Easter keys | keyspace (`coords_for`) | p464.003–008; p566.058; p557.013 | 15 + 4 |
| 6 | Transferred John the Forerunner outranks generic keys | keyspace (`coords_for`) | p557.021, p560.034 | 4 |

Side effect of 6 on the rebuilt table: 2008-01-19 no longer contests the coordinates
`E:-64` (Sargis) and `HEpB 49:62` (Theodosius), so both gain a validated entry; self-check
9,308 correct / 0 wrong / 188 no-entry (was 9,307 / 0 / 189).

## Not fixed (plan)

**Commemorations displaced by Feb 14 in types Ը, Ձ, Ո (52 years).** The Second Volume moves
them (table in section 2); the engine drops them, and in type Ձ serves Mark/Pion on the
Vardanank's new Monday from the validated table. Plan: in the pre-Lent cohort tier
(`_tier_prelent_cohort` / `_PRELENT_COHORT`), add the Second Volume's transfer per Easter
offset of Feb 14 — −43: Theodore joins the Atomians on Easter−62; −52: Vardanank to
Easter−55, Mark/Pion join the Atomians on Easter−62; −59: Voskians join the Sukiasians on
Easter−61 — and withhold `E:-55` in type Ձ. Needs a maintainer decision first: on a day
carrying two commemorations neither volume says whose proper is read (the engine today reads
the first-named), and type Ձ overrides a validated-table hit.

## Print typos met (all read on the image)

- p564.033 «14. Եշ.» for Դշ (type Դ, Feb 14 is a Wednesday).
- p566.069 «14. Դշ.» for Գշ (type Ե, Tuesday).
- p573.049 «28. Բշ.» for 26 (type Ը, Jan 25 is the Sunday at p573.047).
- p463.062 Acts «Ե. 47» for Է.
- p462.073 «վ. 24» for 34 (already in TYPOS.md).
- p465.002 «բ. Տիմ. Դ. 8. Փութասջիր գալ» — the incipit is 2 Tim 4:9 in the 1895 text; a Zohrab-type division, not a typo (`tonatsooyts-errata.md` §4).
