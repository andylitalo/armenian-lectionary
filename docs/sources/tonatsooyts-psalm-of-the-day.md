# The psalm of the day (Ճաշու սաղմոս)

Status: **research notes, decisions and scope, 2026-12-10.** Nothing ships from this file yet.
It records:

- how the engine will find the psalm verse of the Jashoo (Ճաշու) service for a date;
- every discrepancy between sources, each with its explanation, citation and decision;
- what is still to decide.

The Tōnats'oyts (Jerusalem 1915) governs (decision 1 below). The other sources are
witnesses:

- the 1895 Constantinople Bible (arak29), for verse numbers;
- companion.achrct.org (the ACHRCT companion), as a ground-truth check;
- the printed Օրացոյցներ, as precedent.

## Decisions (maintainer)

| # | Decision | Date |
|---|---|---|
| 1 | **The Tōnats'oyts governs.** Where the Jashots or the companion differs, the difference is out of scope. | 2026-12-10 |
| 2 | **Verse numbers come from arak29** (1895 Grabar Bible), cached in `church/docs/versification-tools/arak29_raw/`. | 2026-12-10 |
| 3 | **One verse**: the verse the incipit sits in. | 2026-12-10 |
| 4 | **2026-12-26 follows the book** (St Stephen, Ps 5). | 2026-12-10 |
| 5 | **The Jashoo psalm only** in this PR. The Մեսեդի and the service-specific psalms (Morning, Evening, dismissal, water blessing, Holy Week and the great feasts) come in a later PR and release. | 2026-12-10 |
| 6 | Holy Week and the great feasts: **leave the field empty** in this PR. | 2026-12-10 |
| 7 | **Rule A is adopted** as inferred rule IR-9 (`docs/sources/inferred-rules.md`). | 2026-12-11 |
| 8 | **The Lenten Wednesday/Friday psalm after the readings goes with the Մեսեդի**, in the later PR. | 2026-12-11 |
| 9 | **Report the companion's errors** C2 and C3 (`church/docs/achrct-companion-corrections.md` §5). C4 turned out to be a multi-psalm cue and stays open. | 2026-12-11 |
| 10 | **Not part of 3.0.0, and not derived from the readings.** The psalms are their own layer, keyed by the day (its observances and weekday) and the hour. The readings only help the build find each day's entry. | 2026-12-11 |
| 11 | **Served as a list** of items (hour, kind, refs, cue, basis), empty when there is none, from a separate `/psalms` endpoint. | 2026-12-11 |
| 12 | Multi-psalm cues serve nothing until their schema is designed. | 2026-12-11 |

## How the psalm is found

The build (`dev/build_psalms.py`) does this for every day of 2001–2027. The runtime only
looks its answer up.

1. **Date → the day's Volume I entry.** The engine's served readings are the bridge, and
   only at build time. The print pass
   (`church/docs/versification-tools/print_pass/table.json`) places each served citation
   at the print lines where it appears. The entry is anchored on a line of the first,
   second or third reading, whichever has the most of the day's later readings following
   it in order within 45 lines; ties go to the earlier reading. The first readings are
   often the morning or vigil Gospels, printed in another entry. The entry opens at the
   last day heading before the anchor (a weekday, `Յ…ում աւուր`).
2. **Entry → the Midday item.** Walk the entry, keeping track of the hour:
   - `Առաւօտու` / `յառաւօտուն` open the morning. `Յերեկոյին`, `Արձակման` and `Հսկման`
     open another hour, and the cue before them is dropped.
   - `Ճաշու`, or the Trisagion `Սուրբ աստուած`, opens the Midday.
   - A Gospel before the Midday opens is the morning's or the vigil's, marked or not, and
     so is the psalm before it. The Midday readings never open with the Gospel, because
     the Apostle comes first.
   - The item is the **last** cue before the first Midday reading. A reading counts only
     with a citation after it (`Առակ. ԺԵ. 27.`), so hymn titles such as «Թագաւոր
     յաւիտեան» don't count.
   - A cue right after `Ալէ.` is an Alleluia verse, not the psalm.

   The cue's printed forms are `Ճաշու սաղ. N. incipit`; `Սաղ. N. incipit` after the
   Midday hymn on saints' days; a cue with no number (`Ճաշու Սաղ. Քեզ վայելէ`, p460.031);
   `սաղմոս ըստ աւուր պատշաճին` (rule A); a `Մեսեդի` (Lent, next PR); and the rubric
   «Սաղմոս, գիրք եւ աւետարան առաւօտեանն է» (the morning's psalm, book and Gospel), which
   serves nothing for now. `կց.` marks the verse sung and `փոխ.` the refrain; one verse
   means the `կց.` verse. A cue whose further incipits open other psalms (Eastertide's
   three-psalm cues) is **multi-psalm** and serves nothing (decision 12).
3. **Cue → verse, once per cue.** Each distinct cue is one row of the reviewed cue table,
   `dev/psalm_cue_review.tsv`, keyed by number and incipit.
   - Spellings fold (`վայել է` = `վայելէ`, a leading `ըզ` = `զ`), and the performance
     words `ողբաձայն` and `ստողոգի` are dropped.
   - A short form (`Կեցո`) is the same cue as the longer ones of the same psalm it begins
     (`Կեցո զծառայս`), as long as they form one chain. A cue with no number takes its
     chain's number.
   - The verse is the **first** verse of the named psalm whose arak29 text starts with the
     incipit. Failing that, the first that contains it, then a close fuzzy match. The
     first occurrence is what resolves the doubled openings of Ps 28, 31, 61 and 102 to
     28:1, 31:1, 61:2 and 102:1, and the refrain of Ps 106 to 106:1; the companion agrees
     on each.
   - A number that finds nothing is tried in its confusable spellings (Գ/Դ, Ե/Զ/Է/Ը, Ի/Խ).
     The words win (P1–P10).
   - A reviewer's row (`status` = `override` or `approved`) beats all of this: B1, B2,
     Ps 87:7 «Եդին զիս» and Ps 142:10 «Հոգի քո սուրբ եւ բարի» are overrides.
4. **Armenian → KJV.** arak29 annotates KJV numbers only where a chapter changes. So the
   KJV verse comes from aligning arak29's English column to the KJV text, as
   `print_pass/align.py` does, with the window widened to chapters c-1..c+2 for the
   psalter.
5. **Day → psalm.** Days are grouped by their `ObservanceIds`. A group is served when all
   its days resolve to the same verse. Failing that, it is served per weekday when each
   weekday's days agree; otherwise nothing is served. Great feasts and Holy Week are left
   out (decision 6). The runtime serves a date by its `ObservanceIds` and weekday, so it
   covers any year. A combination unseen in 2001–2027 serves nothing: that is 249 of the
   54,788 days outside that range, all feast collisions.

**Text used:** the 2026-12-04 book-wide OCR, `church/docs/lectionary-verification/book.bookwide.txt`.
It is assembled from grabar-ocr's `runs/bookwide` predictions over the line ids in
`data/verified_lines/` on main. The print pass uses the same line ids. Every printed
numeral a decision below rests on was checked on its line image
(`grabar-ocr/runs/ocr_eval/ceiling_crops/<line id>.png`).

**Build:** `python dev/build_psalms.py` writes `armenian_lectionary/data/psalms.json` and
the cue table, and keeps the reviewer's columns. `--check` fails if either file would
change. Inputs, under `CHURCH_WORKSPACE` (default `~/church`):

- the book-wide text above;
- `print_pass/table.json`;
- `docs/versification-tools/arak29_raw`;
- the KJV USFM zip from `hye_pray`'s scripture cache.

`tests/test_psalms.py` runs `--check` when they are present.

## Verification against the companion

The companion's pages were read on 2026-12-10, at 7 s or more per page. The site is being
edited live: record numbers changed between two visits that day. The first December read
waited only 1.8 s per page and was stale by a day from 12-26 on; the tables below are the
re-read.

### December 2026: 27 of 31 agree

Every day agrees except four, and all four are explained:

| Date | Companion | Ours (Arm. = KJV) | Why |
|---|---|---|---|
| 12-07, 12-21, 12-22 | 116:16 (A115:16) | 115:15 = 116:15 | C2 below (companion error) |
| 12-10 | 149:5-6 (A149:5-6a) | 5:12 = 5:11 | J1 below (decision 1) |

The 27 that agree include all of the following:

| Group | Dates | Psalm (Arm.) |
|---|---|---|
| Sundays | 12-06, 12-13, 12-20, 12-27 | 64:2 |
| Wednesdays | 12-02, 12-16, 12-23 | 85:2 |
| Fridays | 12-04, 12-11, 12-18, 12-25 | 97:3 |
| Saturdays | 12-05, 12-12, 12-14, 12-15 | 131:9 |
| St Stephen | 12-26 | 5:13 |
| Nativity fast (rule A) | 12-30, 12-31 | 85:2, 98:5 |

### August 2026: 26 of 31 agree

| Date | Companion | Ours | Why |
|---|---|---|---|
| 08-06, 08-31 | 116:16 (A115:16) | 115:15 = 116:15 | C2 |
| 08-10 | 145:13a (A144:13a) | 144:13 = 145:13 | Same verse; the companion marks a half verse (counted as agreeing) |
| 08-15 | none shown | 47:9 = 48:8 | The engine serves the Dedication of Holy Etchmiadzin here, and its entry prints `Սաղ. ԽԷ. Աստուած զհիմունս էարկ` (p520.037) |
| 08-16 | 131:8 (A131:8) | nothing | The Assumption: a great feast (decision 6) |
| 08-30 | 111:3 (A110:3) | 64:2 = 65:1 | C3: the companion serves the morning psalm |

The Assumption octave's three-day cycle (71:6, 47:12, 131:8) agrees on all seven of its
days.

## Rule A: "the psalm proper to the day" (adopted as IR-9)

**What the print says.** The Nativity fast's first day prints only
`Ճաշու ժամամուտ, շարական եւ սաղմոս ըստ աւուր պատշաճին` (p549.035–037): "the Jashoo hymn
and psalm proper to the day". Its later days print no psalm at all (p549.042 onward). No
rule says what "proper to the day" means, so this is an **inferred rule**: IR-9 in
`docs/sources/inferred-rules.md`, adopted 2026-12-11.

**Proposed rule.** On a Nativity-fast weekday with no psalm of its own, serve the weekday
psalm of the week-long fasts:

| Weekday | Psalm | Arm. = KJV |
|---|---|---|
| Monday | ՃԽԴ «Արքայութիւն քո» | 144:13 = 145:13 |
| Tuesday | Ե «Երկիրպագից ի տաճար» | 5:8 = 5:7 |
| Wednesday | ՁԵ «Կեցո զծառայս» | 85:2 = 86:2 |
| Thursday | ՂԸ «Բարձր արարէք» | 98:5 = 99:5 |
| Friday | ՂԷ «Տեսին ամենայն» | 97:3 = 98:3 |

On a Saturday or Sunday in the fast, the day's own entry prints its own cue, so the rule
never fires.

**Printed precedent.** The print gives exactly this weekday set for **all four** other
week-long fasts:

| Fast | Lines (Mon–Fri) |
|---|---|
| Transfiguration | p512.087, p513.002, p513.010, p513.017, p513.024 |
| Assumption | pp.519–520 |
| Holy Cross | p.528 |
| Advent | p543.055, p543.062, p543.070, p543.076, p543.082 |

The only fast week that differs is Elijah's (pp.504–505), which falls inside Pentecost's
octave and has its own psalms.

**Companion.** It agrees on all 11 Nativity-fast days read:

| Date | Weekday | Companion | Rule A |
|---|---|---|---|
| 2025-12-30 | Tue | 5:7 (A5:8) | 5:8 ✓ |
| 2025-12-31 | Wed | 86:2 (A85:2) | 85:2 ✓ |
| 2026-01-01 | Thu | 99:5 (A98:5) | 98:5 ✓ |
| 2026-01-02 | Fri | 98:3 (A97:3) | 97:3 ✓ |
| 2026-12-30 | Wed | 86:2 (A85:2) | 85:2 ✓ |
| 2026-12-31 | Thu | 99:5 (A98:5) | 98:5 ✓ |
| 2027-01-01 | Fri | 98:3 (A97:3) | 97:3 ✓ |
| 2027-01-04 | Mon | 145:13a (A144:13a) | 144:13 ✓ |
| 2027-12-30 | Thu | 99:5 (A98:5) | 98:5 ✓ |
| 2027-12-31 | Fri | 98:3 (A97:3) | 97:3 ✓ |
| 2025-01-02 | Thu | 99:5 (A98:5) | 98:5 ✓ |

**Օրացոյց.** No edition prints the Jashoo psalm for these days:

- **Antelias** (2020–2025) gives only the readings.
- **Etchmiadzin 2020 and 2025** print the *hymn* half of the same rubric, and it follows
  the fast-week weekdays:
  - Wednesday «Փառաբանութիւն» and Friday «Որ յանէից» are p.543's Wednesday and Friday
    hymns.
  - Tuesday and Thursday get «Քրիստոս Աստուած», p.543's Monday hymn (p.543 prints none
    for Tuesday or Thursday).

  That is indirect support: the Օրացոյց reads "proper to the day" as "this weekday's
  fast-week proper".

**Applies to:** 118 days in 2001–2027, about 4 to 5 per year.

## Lent: checked against the companion (next PR)

Lenten weekdays print a **Մեսեդի** in the Jashoo psalm's place, before the readings
(`Ճաշու Մեսե. ՃԻԷ. Երանի ամենեցուն`, p467.005). Lenten Wednesdays and Fridays also
print a psalm **after** their Old Testament readings, sung with its refrain in full:

- Wednesday: `Սաղ. Ծ. Ողորմեա ինձ աստուած. զփոխն լման ասա` (p467.021–023);
- Friday: `Սաղ. Խ. Ես ասացի տէր ողորմեա …` (p467.039–040).

The companion (read 2026-12-10) shows the same two items:

| Date | Day | Companion block | Print |
|---|---|---|---|
| 2026-03-03 | Tue | **Mesedi** 128:1 (A127:1) | `Մեսե. ՃԻԷ. Երանի ամենեցուն` ✓ |
| 2026-02-19 | Thu | **Mesedi** 71:9 (A70:9) | `Մեսեդ. Հ. Մի՛ ընկենուր` ✓ |
| 2026-02-18 | Wed | **Psalm** 51:2 (A50:3) | the psalm after the readings, `Սաղ. Ծ. Ողորմեա` ✓ (the Մեսեդի ԼԷ is not shown) |
| 2026-02-20 | Fri | **Psalm** 41:4 (A40:5) | `Սաղ. Խ. Ես ասացի` ✓ |
| 2026-03-11, 03-25 | Wed | Psalm 77:1, 86:15 | their own entries' psalm after the readings |
| 2026-02-17, 03-10, 03-19 | Tue/Thu | nothing shown | Մեսեդի printed; the companion omits it |

So the companion treats the Lenten Մեսեդի as a Mesedi, not a Psalm. That fits decision 5
(Մեսեդի next PR). The Wednesday/Friday psalm after the readings is a Jashoo psalm, but it
is sung whole with its refrain, so it goes with the Մեսեդի PR too (decision 8).

## Discrepancy register, by source

Status values: **decided** (maintainer), **convention** (an existing project rule applied),
**proposed** (awaiting the maintainer).

### P: the print against its own words (printed number vs incipit)

Each numeral below was read on its line image: the print itself has the wrong number, so
these are not OCR errors. The convention is the print pass's Option B: the words decide
the verse, and the note records what was printed.

| Id | Line | Printed | Incipit | Verse by the words (Arm. = KJV) | Explanation | Status |
|---|---|---|---|---|---|---|
| P1 | p459.037 | ՂԷ (97) | Աւետարանեցէք | 95:2 = 96:2 | Է printed for Ե | convention |
| P2 | p493.024 | ՂԳ (93) | Եկայք ցնծասցուք | 94:1 = 95:1 | Գ printed for Դ | convention |
| P3 | p510.042 | ՃԺԷ (117) | Պատուական է | 115:15 = 116:15 | Է for Ե; Ps 117 has no such verse | convention |
| P4 | p512.048 | ՂԸ (98) | Տեսին | 97:3 = 98:3 | Ը for Է | convention |
| P5 | p512.087 | ՃԽԳ (143) | Արքայութիւն քո | 144:13 = 145:13 | Գ for Դ | convention |
| P6 | p534.030 | ՁԸ (88) | Հիմունք նորա | 86:2 = 87:1 | Ը for Զ | convention |
| P7 | p534.068 | ՂԸ (98) | Պատմեսցեն | 96:6 = 97:6 | Ը for Զ. Ps 98 has no such verse. | convention (probable) |
| P8 | p535.006 | ՃԽԳ (143) | Օգնութիւն է մեզ | 123:8 = 124:8 | Խ for Ի | convention |
| P9 | p545.045 | ՃԻԴ (124) | Եթէ ոչ տէր էր առ մեզ | 123:1 = 124:1 | Դ for Գ | convention |
| P10 | p487.092 | ԻԷ (27) | Դատ արա ինձ Տէր | 25:1 = 26:1 | Է for Ե. It is not Ps 42:1 «… Աստուած». | open: inside an Eastertide multi-psalm cue, which serves nothing yet |

The OCR's own misreads of correctly printed numbers (`ԶԵ` for `ՁԵ`, `ԿՑ` for `ԿԴ`,
`ՃժԺԵ`) were in the older `corpus/` text and are gone from the book-wide text.

### B: the print against arak29 (wording and verse division)

The incipits quote the church's liturgical psalter, whose wording and verse divisions
sometimes differ from the 1895 Bible.

| Id | Cue (line) | arak29 | Decision (Arm. = KJV) | Evidence | Status |
|---|---|---|---|---|---|
| B1 | ՃԼԱ «Քահանայք քո» (p544.005 and ~40 more) | 131:9 reads «Երիցունք քո» | 131:9 = 132:9 | the KJV text, "Let thy priests be clothed", is the same verse | convention (hand entry) |
| B2 | ՁԵ «Կեցո զծառայս» (p545.031 and ~30) | 85:2 «… փրկեա զծառայս քո» | 85:2 = 86:2 | «զծառայս քո» is in the verse; KJV "save thy servant" | convention |
| B3 | Mid-verse incipits: Ե «Երկիրպագից» (5:8), ՂԷ «Տեսին ամենայն» (97:3), ԽԴ «Տարցին» (44:15), ԺԴ «Զերկիւղածս» (14:4), ԿԵ «Անցաք» (65:12), Ե «Տէր որպէս զինու» (5:13), ՃԽԲ «Հոգի քո» (142:10), Ե «Պարծեսցին» (5:12) | the incipit starts inside the arak29 verse | the arak29 verse that holds it | decision 3 (one verse) | decided |
| B4 | ՃԺԵ «Պատուական է» | the liturgical verse joins Bible 115:15 and 115:16 (the companion's Armenian shows the join) | 115:15 = 116:15, the verse holding the incipit | decision 3 | decided |
| B5 | ՃԽԷ «Գովեա Երուսաղէմ» (p534.010; also p490.011, inside an Eastertide multi-psalm cue) | arak29 numbers LXX Ps 147 from verse **12**, following the Hebrew | 147:12 = 147:12 | arak29 row 147:12 | served as 147:12 (p534.010) |

### J: the print against the Jashots

| Id | Date | Print | Jashots | Decision | Status |
|---|---|---|---|---|---|
| J1 | 2026-12-10 (Martyrs of Sebastia) | `Ճաշու սաղ. Ե. Պարծեսցին` (p546.060–061; the `Ե` is confirmed on the image) = Ps 5:12 = KJV 5:11 | Ps 149:5-6a (1967 p.347, 1872 p.735, per the companion) | serve Ps 5 | decided (1) |

### C: the print against the companion

| Id | Dates | Companion | Print / ours | Explanation | Status |
|---|---|---|---|---|---|
| C1 | 2026-12-10 | 149:5-6 | 5:12 = 5:11 | J1: the companion follows the Jashots | decided (1) |
| C2 | every «Պատուական է» day (12-07, 12-21, 12-22, 08-06, 08-31 …) | `Psalm 116:16 (Armenian 115:16)`, English "O Lord, I am your servant…" | 115:15 = 116:15 | The sung verse joins 115:15 and 115:16 (B4). The companion labels it 115:16 and drops 116:15's English ("Precious in the sight of the LORD…"). | ours stands; reported (decision 9) |
| C3 | 2026-08-30 (Third Sunday of the Assumption) | 111:3 (A110:3) | 64:2 = 65:1 | The Midday rubric is «Ճաշու ամենայն ինչ Յարութեան է։ Սաղ. ԿԴ. Քեզ վայել է» (p525.084–085), the Sunday psalm. The companion took the morning cue `Սաղ. ՃԹ. Ի վայելչութիւն … Ասաց տէր ցտէր` (p525.078–079), and misnumbered that too: «ի վայելչութիւն» is 109:3 (its refrain is 109:1), not 110:3. | ours stands; reported (decision 9) |
| C4 | the day of p489.044 (Eastertide) | 44:7 = 45:6 | open | The print reads `ԽԴ. Աստուած ականջօք. Բղխեաց սիրտ իմ. Աստուած մեր ապաւէն` (ԽԴ confirmed on the line image; the book-wide consensus's `ԽԳ` is an OCR slip). The three incipits open Ps 43, 44 and 45, and ԽԴ is the middle one, so this is a multi-psalm cue, not a misprint. Neither 43:2 nor the companion's 44:7 is settled. | open: decide when Eastertide is built; not reported |
| C5 | Lenten Tue/Thu (2026-02-17, 03-10, 03-19) | nothing | a Մեսեդի is printed | the companion omits it | next PR |

### O: the print against the Օրացոյց

No Օրացոյց prints the daily Jashoo psalm, so there is no direct disagreement.

- Etchmiadzin prints the Jashoo hymn.
- Antelias prints psalms only for the hours of great feasts. It writes Psalm 5 as
  `Սղ. Ե.` (Easter Tuesday, `Սղ. Ե. «Տէր որպէս զինու»`), the same numeral as J1.

Their support for rule A is set out above.

## The psalm follows the day

The psalm belongs to the day (its observances and weekday) and the hour, not to the
readings. Over 2001–2027, grouping the days by `ObservanceIds` leaves one psalm per group
everywhere except **second_day_of_great_lent / third_day_of_great_lent**: there, 2 of 25
days in each are the eve of the Presentation (Feb 13), whose entry prints a psalm while
the other Lenten days print a Մեսեդի. Neither serves anything.

Two checks keep the hour honest, because a wrong hour repeated every year is still
consistent:

- **The companion.** December and August 2026 are pinned day by day in
  `tests/test_psalms.py`, with the differences registered.
- **Sundays.** An ordinary Sunday's Midday psalm is the Resurrection psalm, ԿԴ «Քեզ
  վայելէ» (64:2). Every Sunday of 2001–2027 that serves another psalm is a feast with its
  own:
  - the Eastertide Sundays and Pentecost (142:10);
  - Etchmiadzin (117:24);
  - the Assumption octave (71:6);
  - the Cross feasts (4:7);
  - the Marian feasts (67:12);
  - the Nativity octave and the Naming (2:7, 109:3, 97:2 and others).

## Coverage over 2001–2027

The build prints this breakdown. Over the 9,861 days in range:

| Days | State |
|---:|---|
| 7,368 | a printed Midday psalm |
| 118 | the Nativity fast: rule A (IR-9) |
| 1,097 | a multi-psalm cue (Eastertide): nothing until its schema is designed (decision 12) |
| 739 | a Lenten Մեսեդի: next PR |
| 351 | great feasts and Holy Week: nothing (decision 6) |
| 76 | the Catechumens' ferial days with no readings: no entry, and the print gives them no psalm |
| 54 | a cue that names no psalm verse: `Դու մանուկ մարգարէ` (Luke 1.76, p460.063) and the Lenten `Ծ. Դարձո զիս տէր` (p466.084; no arak29 verse of Ps 50 reads so) |
| 54 | the entry is not found. **Sts Juliana and Basilla** (27 days): their first reading, Song 8.14, is not placed by the print pass, so the bridge lands on Phebronia's entry (p535.016) and finds nothing. **The 23rd day of Great Lent** (27): its only reading, Job 38.2–40.5, is placed in a November saint's entry (p541); a Lenten weekday's Midday item is a Մեսեդի anyway. |
| 4 | the Feb 13 Lenten days above |

## Would an OCR of the psalter help?

**Not for this PR.** Every Jashoo cue in scope resolves with arak29 plus a short
hand-checked list (B1, B2). The rest of the list is the printed-number cases P1–P10,
settled by their words.

The psalter would answer three things this PR does not need:

1. **The extent of the sung verse** where the liturgical division joins two Bible verses
   (B3, B4). For example, Dec 10's verse is 5:12b-13 and «Պատուական է» is 115:15-16. Under
   decision 3 we serve the verse holding the incipit.
2. **The Lenten Մեսեդի** «Դարձո զիս տէր» (Ծ, p466.084 and 4 more). No arak29 verse of
   Ps 50 reads so. This is next PR's problem.
3. **The Armenian text itself**, if we ever serve it.

So it becomes worthwhile for the Մեսեդի / service-psalm PR, or if we move from one verse to
the full sung verse.

## Open questions

None for the Midday psalm. Later work: the Մեսեդի PR (with the Lenten Wednesday and Friday
psalm after the readings), a schema for multi-psalm cues, the other hours, and Sts
Juliana and Basilla's entry.
