# Second Volume — per-year-type cycles and the section-index

> **Source:** Տօնացոյց (*Tōnats'oyts'*) **Second Volume** (Fourth Jerusalem Edition,
> 1915 — therefore **Julian**), pp. ~555–643. What the engine serves from it is the
> laydown, [`second_volume_laydown.tsv`](second_volume_laydown.tsv) (one row per printed
> day, with line ids), laid onto year types by
> [`../../dev/build_cycles_from_laydown.py`](../../dev/build_cycles_from_laydown.py); how it
> was verified is in [`verification-verify-second-volume.md`](verification-verify-second-volume.md).
> This note keeps what that does not: the preface's rules, the section-index CSV, and the
> findings of the earlier derivation from grabar-ocr's English translation (its coverage
> count, resolution run and build have been removed; see git history).

## What the Second Volume is
One **day-by-day calendar per year-type** (per calendar-letter), giving for each civil
date: weekday, tone, Sunday-number (movable position), **saint/feast identity**, fast
markers, and hymn incipits. Its editorial preface (pp. 555–557) states the operating
rules:

- **It carries no readings** — every entry says "See Volume 1." It supplies the
  *coordinate* (year-type → date → position + saint); readings come from the First
  Volume / the engine's cache.
- **Point Sixth** — saints are "set down plurally … celebrated together indivisibly …
  only the name of the first saint" is printed; celebrate all companions. → defines the
  canonical **saint groups** (the engine's "merge" rule).
- **Point Seventh** — names the *frequently-shifting* feasts: those after the Nativity
  (penitential), after the 2nd week of Vardavar, and the Assumption-week tail (Andrew
  the General & Adrian; Abraham & Khoren; Adeodatus). → exactly the engine's
  floating-saint ceilings.
- **Point Third** — per-letter **leap-year** exceptions (e.g. "when the year is leap and
  the letter is 19, do not celebrate Theodosius here") deterministically resolve the
  saint splits the engine could only guess (e.g. Eugenia-solo vs Eugenios).

## The section-index
`second_volume_index.csv` has **one row per calendar letter Ա..Ք (36)** — the full
year-type space. The calendar letter (`taregir`) is taken as correct; each row records
where that year-type's Second-Volume section is and which "Cycle of the Romans" it is.

| column | meaning |
|---|---|
| `taregir` | the calendar letter (row key), Ա..Ք |
| `easter_md_julian` | the Julian Easter date that letter encodes (Ա=Mar22 … Փ=Apr25) |
| `page` | page where that letter's Second-Volume section begins |
| `cycle` | the **Cycle of the Romans** number (1–7) printed in the section heading |

### The section heading and the cycle number
The heading printed at each section is **ԵՕԹՆԵՐԵԱԿ ՀՌՈՄԱՅԵՑՒՈՑ #** — *"Septenary of the
Romans #"* (the English OCR renders the word inconsistently as "Seven-**year** / Seven-**day**
/ Seven-**week** cycle of the Romans" — they are all the **same Armenian phrase**). The
number `#` runs **1..7 descending** as the letter advances, wrapping 1→7, so it is a closed
form of the letter position:

```
cycle(pos) = ((11 - pos) % 7) + 1          # anchored on Ի (pos 11) = 1
```

Verified against every printed heading Ա..Ի (4, 3, 2, 1, 7, 6, 5, 4, 3, 2, 1) and the later
detected sections (Ծ, Կ, Ճ, Մ, Ս). The `cycle` column is filled by this formula for all 36.

### Verifying / maintaining it
- **Read pages from the scan, not a translation.** The `page` column points to the page
  scan. The English translation the CSV was first checked against is regenerable OCR,
  never the source of truth.
- **Source of truth:** this CSV (repo, version-controlled). All 36 rows are filled and it
  is maintained by hand. A one-off check of each filled `page`'s printed cycle number
  against the row's `cycle` (since removed, with the translation it read) caught p. 619,
  whose heading prints cycle 4 = `Ս`, not `Վ`/cycle 3; the page was moved to `Ս`
  accordingly.
- The laydown's `taregir` and `easter_md` columns agree with this CSV's `taregir` and
  `easter_md_julian` on every row (`Ք` blank in both), which
  `tests/test_second_volume_cycles.py` asserts.

**On row `Ք`:** it intentionally has no Easter date. `Ք` is the **leap-year twin of `Փ`**
(both have Easter at the latest possible, Apr 25); the Julian Easter range itself is only
35 dates (Mar 22–Apr 25). The `Ք` cycle therefore covers only the holidays **before/on the
leap day** (plus Poon Paregentan, the eve of Great Lent — flagged as identical to `Փ` since
both share the same Easter). All 36 sections are now mapped to pages.

## Qualitative learnings (durable)
Specific, non-obvious findings established in this work — worth preserving for future
development and for defending the algorithm to Church authorities:

1. **Easter date locks the whole year's weekdays.** Easter is always a Sunday, so fixing
   its calendar date fixes the weekday of every other date that year (given leap parity).
   This is *why* a Julian perpetual cycle is usable by a Gregorian engine: a Gregorian
   year and the cycle whose (Julian) Easter shares that calendar date have an identical
   weekday grid for all **post-Feb-29** dates. Proven, not assumed — the floating saints
   land on identical civil dates. **Corollary:** January (pre-Feb-29) additionally needs
   **leap parity** to match, because Feb 29 sits between January and Easter.

2. **The engine's failure was a *fixed-order* laydown, and it was systematically wrong —
   not merely unvalidated.** It lays the summer/January saints in one canonical order
   every year; their real placement shifts by year-type. On the 22 residual floating-saint
   days of 2014–2026 (the earlier derivation's resolution run) the engine's best guess
   disagreed with ground truth on **19**. The laydown-built cycle returns the saint the
   print names. In the cached years 2001–2026 it gives a pool saint to 345 days, and on
   all 345 that saint's readings are the ones the reference cache records (58 of them
   served by the cycle tier itself, the rest by the validated table or a composite;
   measured 2026-12-31). How the laydown was checked against the print:
   [`verification-verify-second-volume.md`](verification-verify-second-volume.md). So
   this is a **correctness** fix, not just a coverage fix.

3. **The shifting feasts are a known, named, finite set** (preface §7): the post-Nativity
   penitential saints; the post-Vardavar (week 2+) saints; and the Assumption-tail —
   **Andrew the General & Adrian, Abraham & Khoren, Adeodatus**. The recurring summer
   cluster is Peter/Blaise → Anton → Athanasius/Cyril → Gregory the Theologian →
   Vahan/Eugenia → Eugenios/Macarius → Triphon. Because the set is finite and named, the
   problem is bounded.

4. **Saint identity is the stable key; readings follow it.** The Second Volume gives the
   *identity* per (year-type, date); a saint's proper readings are invariant, so
   `identity → readings` is a fixed lookup (the engine holds it in
   `armenian_lectionary/data/saint_readings.json`). The Second Volume need never carry
   readings — that is by design (preface: "See Volume 1").

5. **Andrew/Adrian is the genuinely hard case.** Preface §3 marks it leap-dependent ("their
   feast is on the final letter … on the tenth Sunday"); it accounts for the residual
   `cycle ≠ ground-truth` January cases. It is the one floating feast whose resolution
   needs the leap small-print, not just the year-type calendar.

## Related
- [`great_paschal_cycle_index.md`](great_paschal_cycle_index.md) — civil year → Taregir.
  Not what selects a year's section: that is its Gregorian Easter (learning 1 above;
  `dev/paschal_index.taregir_for` answers a different question).
