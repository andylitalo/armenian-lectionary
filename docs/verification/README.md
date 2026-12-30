# Verification

What the engine has been checked against, and every discrepancy found between our sources:
the Տօնացոյց (Jerusalem, 1915), the official Օրացոյցներ, the Ճաշոց (Jerusalem, 1967) and
sacredtradition.am. The Տօնացոյց is the primary source. The Օրացոյցներ verify the engine
against the Church's published practice, the Ճաշոց is a second opinion on how to read the
print, and sacredtradition.am is where the engine's table started; none of them overrides a
clear rubric of the Տօնացոյց. A
discrepancy is recorded where it was found, decided by the maintainer, and either corrected
in the engine (with its registry entry in `dev/source_corrections.py`) or recorded as not
changed, with the reason.

## Registers

| File | What it lists |
|---|---|
| [`tonatsooyts-errata.md`](tonatsooyts-errata.md) | Every misprint found in the printed Տօնացոյց, with the line, the evidence and what the engine does; the printed numbers its own words disagree with; and transcription readings the line image corrects |
| [`oratsoyts-errata.md`](oratsoyts-errata.md) | The misprints in each official Օրացոյց, edition by edition, and the spans and practices in which an edition departs from the Տօնացոյց |
| [`oratsoyts-classes.tsv`](oratsoyts-classes.tsv), [`oratsoyts-cross-edition.md`](oratsoyts-cross-edition.md) | The class of every difference between an Օրացոյց and the engine, one row per difference, and the table generated from it (`dev/oratsoyts_cross_edition.py`): the print's line, the engine's reading and what each edition prints |
| [`tonatsank-classes.tsv`](tonatsank-classes.tsv), [`tonatsank-etchmiadzin-2020.tsv`](tonatsank-etchmiadzin-2020.tsv) | The Etchmiadzin 2020 Տօնացանկ: the classes its citations need beyond `oratsoyts-classes.tsv`, reviewed by hand, and the register generated from them (`dev/tonatsank.py`), one row per citation with its page, the engine's reading and offices, and the Օրացոյց's status |
| [`see-observance-names.tsv`](see-observance-names.tsv), [`see-observance-names.md`](see-observance-names.md), [`see-observance-names-review.md`](see-observance-names-review.md) | Each component of the Etchmiadzin Օրացոյցներ's day headings and end-of-day notes (a name), the catalog id it resolves to or is proposed for, and its review status (`dev/see_observance_names.py`); the doc gives the method, the counts and the review queue, the review view the review rows by kind and proposed id. A draft: nothing is served from it |
| [`chashots.md`](chashots.md) | Where the Ճաշոց differs from the Տօնացոյց, and the pages not yet read that bear on open questions |
| [`sacredtradition-discrepancies.md`](sacredtradition-discrepancies.md) | Each kind of difference between sacredtradition.am and the print, and where it is registered; §7 lists all 45 the sweep of 2026-12-23 found (ST-01 to ST-45), each marked corrected, partly corrected, kept or not served |
| [`../sources/unresolved-conflicts.md`](../sources/unresolved-conflicts.md) | Where the engine departs from each source, case by case; the questions the print does not settle by itself and on which the other sources disagree |

## Verifications

| File | Checked against | Scope |
|---|---|---|
| [`oratsoyts.md`](oratsoyts.md) | Antelias 2020–2026; Etchmiadzin 2013–2016, 2019, 2020, 2022–2027; Constantinople 2021 | Every day of twenty editions, each disagreement taken back to the Տօնացոյց |
| [`tonatsank-etchmiadzin-2020.md`](tonatsank-etchmiadzin-2020.md) | The Etchmiadzin 2020 Տօնացանկ (every day's readings, weekdays included), and the Etchmiadzin 2020 Օրացոյց | Every day of 2020; each citation, with its page and class, in [`tonatsank-etchmiadzin-2020.tsv`](tonatsank-etchmiadzin-2020.tsv) |
| [`../sources/calendar-checks.md`](../sources/calendar-checks.md) | Antelias and Etchmiadzin, chosen days | The Օրացոյց entries behind 2.2.0's decisions and IR-2, IR-3, IR-7 |
| [`../sources/verification-verify-annunciation.md`](../sources/verification-verify-annunciation.md) | The Տօնացոյց | The Annunciation (April 7) and its eve |
| [`../sources/verification-verify-prelent.md`](../sources/verification-verify-prelent.md) | The Տօնացոյց | The pre-Lent weeks served from the First Volume |
| [`../sources/verification-verify-presentation-eve.md`](../sources/verification-verify-presentation-eve.md) | The Տօնացոյց | The winter fixed-feast collisions: January 13, February 13 and 14 |
| [`../sources/verification-verify-summer.md`](../sources/verification-verify-summer.md) | The Տօնացոյց | The weeks between the Transfiguration and the Assumption |
| [`../sources/verification-verify-second-volume.md`](../sources/verification-verify-second-volume.md) | The Տօնացոյց, Second Volume | Saint days served from the Second Volume |
| [`../sources/verification-verify-decisions.md`](../sources/verification-verify-decisions.md) | The Տօնացոյց | The open questions, taken back to the Տօնացոյց |
| [`../observance-name-corrections.md`](../observance-name-corrections.md) | sacredtradition.am's own Armenian | Every feast name the engine serves differently from the site |

Rules not printed in the Տօնացոյց, which the engine follows on the maintainer's decision,
are in [`../sources/inferred-rules.md`](../sources/inferred-rules.md).
The print's citations the engine serves in place of the source's are in
[`../sources/print-serve.tsv`](../sources/print-serve.tsv), and the 1895 base and the KJV and
Nor Ejmiatsin ranges of every served reading in
[`../sources/print-alignment.tsv`](../sources/print-alignment.tsv).

The publishers' calendars are not committed. The registers quote their citations only. The
maintainer keeps the PDFs, the extracted text and a copy of each edition's errata in
`church/resources/oratsoyts/<publisher>/<year>.*`; `dev/oratsoyts_pdf.py` and
`dev/verify_oratsoyts.py` reproduce the comparison from them.

Licensed CC BY-NC 4.0, like `docs/sources/`; see [`LICENSE`](LICENSE).
