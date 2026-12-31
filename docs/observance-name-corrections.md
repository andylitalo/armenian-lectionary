# Feast-name corrections: where the engine departs from sacredtradition.am

The engine reproduces sacredtradition.am's feast name on **every one of the 9,496 days it
publishes** for 2001–2026. That is the accuracy contract, and it has a consequence worth
stating plainly:

> Matching the source perfectly means reproducing the source's mistakes perfectly.

This document records every place the engine deliberately does **not** reproduce the
source, and the evidence for each. It is the companion to
[`dev/observance_name_review.tsv`](../dev/observance_name_review.tsv), which lists all 392 distinct
name components with the approved English spelling, the source's own Armenian, and the
questions still open.

## How a correction is justified

Only one kind of evidence counts: **the source contradicting itself.** Never an editorial
preference, never "this reads better."

The strongest form of that evidence is the source's own Armenian. sacredtradition.am
publishes each day in English and in Armenian independently, so the two are separate
witnesses to the same feast — and where they disagree, one of them is wrong on the
publisher's own account. That is an oracle no amount of cross-year comparison provides: a
mistake the source makes in all 26 years is invisible to every consistency check, and
visible immediately in the Armenian.

Where nothing establishes the intended form, the source stands as published and the
question is recorded in the review table instead. Those rows are listed at the bottom.

### The one declared exception: disambiguation

A name can be *wrong* in a way self-contradiction cannot detect: correct as far as it goes,
and still not identifying the observance it names. "Fast day" was the case that forced the
distinction — one string standing for six different observances (§5). There the Armenian
happened to be more specific, so the repair fit the rule above. It does not always.

So there is exactly one other admissible justification, and it is deliberately narrow. A
**disambiguation** may land when all four hold:

1. the served text does not identify the observance a reader is looking at;
2. **both** languages are equally unspecific, so no self-contradiction exists to appeal to
   — if the Armenian *is* more specific, this is an ordinary §1 correction, not this;
3. what the observance actually is can be established from the calendar itself, not from
   preference — its date, its position, and what the surrounding days do;
4. the added words state only that established fact, and contradict nothing the source says.

This is a weaker warrant than the rest of this document and is meant to stay rare: one
correction uses it (§6). "This reads better" still never qualifies, and neither does a name
that is merely terse — §6 changes a name that gives the reader no way to tell *which* fast
begins, on the only day of the year that it does.

### A second, weaker warrant: matching the rest of the corpus

A handful of §5/§10 corrections use a different, still-narrower justification: not the
source contradicting itself, but the served text contradicting how the *rest of the
corpus* already spells the identical construction (a fast's own connector, an article on
a family of Sundays, a saint's title). None of these was found or applied silently — each
was raised, and the fold applied, on explicit request rather than as a default reading of
this document's rules. Where no other instance of the construction exists to check
against, that is stated plainly as a plain editorial choice, not dressed up as evidence.

Detection: [`dev/audit_source_anomalies.py`](../dev/audit_source_anomalies.py) (nine
detectors) plus a read of all 187 commemoration components by hand — the corpus is small
enough that exhaustive human review is practical, and two of the corrections below came
only from that.
Enforcement: `tests/test_source_text.py` (the detectors stay silent) and
`tests/test_observance_name_review.py` (the engine serves the approved names).
Registry: the `approved_en` / `approved_hy` columns of `dev/observance_name_review.tsv`, and
nothing else. `build_ground_truth.py` freezes the row and `apply_ground_truth` resolves a
component by whole-component lookup — `source_en` and `approved_en` are both keys, and the
answer is always `approved_en` verbatim. There is no substring pass and no word-level fold,
so a correction can only ever land on the component a reviewer actually looked at.

---

## 0. 3.0.0 — clearer wording from the ACHRCT Companion

From 3.0.0, 61 commemorations change their English name on the wording of the ACHRCT
Armenian Liturgical Companion (companion.achrct.org), and two their Armenian. Every
commemoration served in 2026 was compared with the Companion's day page, and the eleven that
do not fall in 2026 were compared on a year where they do. This is a different warrant from
every section below. Here the source does not contradict itself; the Companion's text is
simply the better English, and the Armenian (`approved_hy`, the source's own) is the witness
it is checked against. The rule:

- **Its wording is adopted where it is clearer or more correct**: it names a saint's see,
  role or relationship we left out and an Armenian Church source supports (below; `St.
  Theodore the General`, matching the Armenian `զօրավարին` and the print, p467.041; `Sts.
  Vartan the General and His Companions, the 1036 Martyrs Who Died in the Great Battle of
  Avarayr`), or it follows the Armenian more closely
  than ours did (`Mother of God` for `Աստուածածնի`).
- **An addition stays only where an Armenian Church source supports it** (maintainer,
  2026-12-19). Where the English adds something the Armenian name lacks (a place, see,
  title, rank, relation or number), the addition stays only if an Armenian Church source
  supports it, and the row's note names that source by URL. The source is the calendar of
  the Armenian Church's diocese in Georgia (armenianchurch.ge), which has a page for each
  commemoration; 42 ids cite one. Of the 55 place phrases the Companion adds, 31 are kept
  (`Gordius of Caesarea`, `Mark the Bishop of Arethusa`, `Blaise the Bishop of Sebastia`,
  `of Avarayr`, …) and 24 dropped. Four are dropped because the page contradicts them:
  Callistratus `of Africa` (Chalcedon), Theodore and Eleutherius `of Bithynia` (Eleutherius
  lived in Galatia), Christopher `of Scythia` (Lycia), and Demetrius `of Thessaloniki`, whom
  the page makes a Persian-born hermit, not the Thessaloniki martyr. The rest are dropped
  because no page states them (`Tryphon of Phrygia`, `Barsauma of Edessa`, `(Zeitoun)`,
  `Priests of Armenia`, `Armenian` for the princes Sahak and Joseph, …) or settles them only
  loosely (`Martyrs of Tarsus` for Lucian's companions, tormented at Tarsus and beheaded at
  Anazarbus). Titles and relations kept: `Eustathius the Roman General`, `Theodota the
  Widow` and `Her Three Sons`, `Goharinus of Sebastia and His Brothers`, `Mamas of Gangra`,
  `Pelagia of Tarsus`, `Varus of Egypt`, `Anastasius the Persian Priest`, `Romulus the
  Roman Commander` and `Sergius and Bacchus, Roman Noblemen`. Dropped: Theodota `of
  Lycaonia`, Barbara `of Paphlagonia`, Thecla's `the Disciple of the Apostles`, Mamas's
  `the Hermit` and Eupraxia's `Hermit`. The virgin «Նեքտարինեայ» beside Hermione on
  Eustathius's day is served as `Nectarina (Catherine of Alexandria)` (maintainer,
  2026-12-19). The liturgical books name her Nectarina: «Նեկտարինեայ» in the print
  (p536.028), and `Նեկտարինէ` in the 1967 Ճաշոց (PDF p.685, printed p.259) and the
  Antelias Օրացոյց. Her identification with Catherine of Alexandria is in none of them; it
  comes from the Eastern Diocese calendar (through the Companion) and the Georgian diocese's
  life, which glosses her "Nektarine (Catherine)", daughter of Konstas, governor of
  Alexandria. So it is served in parentheses, and the open question on the row (which
  served the source's bare `Catherine`) is closed.
  `eugenius_macarius_valerius_candidus` is the print's
  single group of five martyrs, not the Companion's two groups of Antioch and Trebizond
  (the page names no place). The Companion's English is also not taken where it drops
  something the Armenian says. Nine ids keep ours outright, each with the reason in its
  note: `andrew_the_general_and_martyrs` (drops `the General`, զօրավարին; the page has
  Andrew from Cilicia, not Melitene), `cyprian_martyrs_and_virgins` (`of Carthage` for the
  Antiochene Cyprian and Justina, whose life the page tells under a Carthage title),
  `gregory_the_illuminator_sons_and_grandsons` (calls Daniel a grandson),
  `patriarchs_barlaam_anthimus_irenaeus` (drops `Patriarchs`, հայրապետացն),
  `menas_hermogenes_eugraphus_and_poor_men` (`Patriarch of Alexandria`: the page has Menas an
  imperial official sent there), and four whose additions all fell to the rule:
  `hermit_sts_tryphon_barsauma`, `theodotus_of_galatia`, `gurias_samonas_and_habibus` and
  `eugenius_macarius_valerius_candidus`. Four take ours plus only the part the Armenian
  supports: the Holy Cross Saturday keeps our `Feast of the Holy Church` and takes only the Companion's `Forefeast of
  the Holy Cross` (below), `St. Anthony the Hermit` takes the English name but
  keeps the print's `ճգնաւորին` (p461.003) over the Companion's `the Great`,
  `patriarchs_ignatius_the_bishop` keeps `Patriarchs` while taking Niphigerd for Marv, and
  `ghevond` names the Ghevondian priests (p465.042 «Ղեւոնդեանց քահանայից») rather than the
  Companion's bishops, priests and deacons. Where the print names a saint differently from
  our English, the print's name is served (`the Other Cyril`, p468.031; `Basiliscus`,
  p542.005). No Theodore carries another Theodore's epithet or city: the Lenten Saturday's
  is `the General` because its Armenian and the print say so (p467.041); Aug 6's
  (`adrian_and_his_wife`) and Dec 22's (`asdvadzadour_the_martyr`, Աստուածատուր) have no
  epithet or city in the Armenian or the print (p527.019–021, p548.010), so they have none
  here either: not the Companion's `of Amasea`, and no longer our `Stratelates` for Aug 6.
- **Where the print is silent, the official calendars govern.** The 1915 print has no April
  24. Our Armenian for it, `Յիշատակ Հայոց ցեղասպանութեան (1915) բիւրաւոր նահատակացն`, was
  sacredtradition.am's alone. Every Օրացոյց to hand (Antelias 2020–2023 and 2025,
  Etchmiadzin 2020 and 2025) names the day `Յիշատակ սրբոց նահատակաց(ն) [մերոց], որք
  կատարեցան յընթացս Հայոց Ցեղասպանութեան վասն հաւատոյ եւ վասն հայրենեաց`, so
  `remembrance_of_the_armenian_genocide` now serves the Antelias form in Armenian and the
  Companion's `Remembrance of the Holy Martyrs of the Armenian Genocide`, which agrees with
  it, in English; neither calendar has `(1915)`. The row's note gives each edition's lines.
  The maintainer decided this on 2026-12-11.
- **`Նաւակատիք` is not dedication.** Two names rendered it so, and the maintainer decided
  both on 2026-12-18 from the print:
  - `feast_of_shoghagat_of_etchmiadzin` (the Saturday before the Assumption) serves `Feast
    of Shoghagat of Holy Etchmiadzin, According to the Vision of St. Gregory the
    Illuminator`, with no `Dedication` (issue #96). The print names it «Տօն է Շողակաթին
    սրբոյ Էջմիածնի ըստ տեսլեան սրբոյն Գրիգորի մերոյ Լուսաւորչին» (p520.023–025, under the
    canon heading «Կանոն սրբոյ Շողակաթին, այսինքն սրբոյ Էջմիածնի», p520.021–022), with no
    «Նաւակատիք». The Armenian's trailing `— Նաւակատիք` is a note on the day, not part of
    its name: the calendars of both Sees set «Նաւակատիք» off as a separate day note on all
    five great-feast eves, as the source does on Holy Saturday (*Known gap* in §4b). The
    print also keeps a separate Etchmiadzin feast on the second Sunday after Pentecost
    (p508.037–040), which is `feast_of_holy_etchmiadzin`, so the two stay distinct. The
    Companion's wording, in our house style, is what is served (`Illuminator` is ours, for
    its `Enlightener`).
  - `feast_of_holy_church_and_forefeast_of_holy_cross` (the Saturday before the
    Exaltation) serves `Feast of the Holy Church and Forefeast of the Holy Cross`. The print
    reads «Շաբաթ. Տօն է սրբոյ Եկեղեցւոյ ՚ի Նաւակատիս սրբոյ Խաչին» (p528.038–039): a feast of
    the Holy Church, kept on the Navakatik (the eve, or forefeast) of the Holy Cross. The
    Church is not dedicated, so neither the source's `in Dedication of Holy Cross` nor the
    Companion's `the Dedication of the Holy Church` is served; its `Forefeast of the Holy
    Cross` renders «՚ի Նաւակատիս սրբոյ Խաչին».

  Neither id changes, though both still say `dedication`: ids never change.
- **Its spellings are corrected where they are slips**, and the row's note says so (7 ids):
  `Aquiphesimeus`, `Theopistus`, `Euphraxis`, `Cesarea`, `Poleuctus`, `Krikoris` and
  `Taracus`, and the French `Lucien` and `Damien`, become the English forms already used in
  the corpus.
- **Armenian names are transliterated as the catalog already does it**: Western consonants
  (`Sarkis`, `Mardiros`, `Vartan`) and `ou` for ու (`Housik`, `Tatoul`, `Sandoukht`,
  `Oulnia`), never the Companion's `oo`/`ee`. So `Hakovik` (Յակովիկ) and
  `Asdvadzadour` (Աստուածատուր), not `Hakoveek` and `Asdvadzadoor`.
- **Ours is kept** where the difference is only style; where the Companion's English drops
  someone its own Armenian names (Febronia on Sep 22, Myron, `the Other Nicholas`, `the
  Relative of Christ`, Saint Mary's mother Anna); and where its spelling of a name we already
  had is a transliteration or another language's form rather than the English one (`Adom`,
  `Soukias`, `Santookht`, `Nuneh`, `Pion`, `Abdelmseh`, `Platon`, `Romanos`, `Adoctus`,
  `Minas`, `Hermolaos`, `Christine`, `Cyriacus`, `Julienne`). A row whose only remaining
  difference was style keeps ours entirely (`Sts. Gayane and Her Companions`, `Sts. Hripsime
  and Her Companions`, `Sts. Thaddeus Apostle of Armenia and Sandoukht the Virgin`, `Sts.
  Virgins Nune and Mane`).
- **Adopted wording is written in our house style**, the one the rest of the catalog uses:
  every word capitalized except articles, conjunctions and prepositions (`His`, `Her`,
  `Martyr`, `Priest`, `Bishop`); one `Sts.` before a list of more than one saint, not `St.`
  repeated; no serial comma in a plain list of names, `, and` only between groups; roles as
  `X the Priest of Y`, not `X, priest of Y`.
- **The great feasts keep our capitals** (`NATIVITY AND THEOPHANY …`, `PENTECOST …`).
- **Calendar labels are not touched**: eves of fasts, the Sundays of Great Lent and
  Eastertide, the Octave and the Median day keep our English (`Third Sunday of Advent`,
  not `Heesnag`).
- **The day each observance falls on is the engine's own**, never the Companion's. Where
  the two list different observances on a day (Jan 1, Holy Thursday and Friday, the
  `Nakhadonag` eves), nothing changed.

In the review TSV each changed row's note starts `3.0.0:` and says why, then `previously:`
with any earlier note: `wording adopted from …, in our house style` (45 ids), the same
with `a slip in its text corrected` (7), `ours, with the part of …'s wording the Armenian
supports` (4), `name from the official calendars` (1), and `kept ours` (9, unchanged
names). A note that applies the rule on additions says what it kept and dropped and cites
the page. Four ids name a whole merged day
rather than one commemoration (`abraham_and_khoren_moneyless_with_asdvadzadour`,
`gennaro_the_bishop_and_mercurius_with_hakovik_and_themistocles`,
`patriarchs_ignatius_the_bishop_and_companions`, and
`virgins_juliana_and_basilla_with_abraham_and_khoren`, 2024-11-25); they are recomposed by
hand from their parts' current wording, so 45 + 7 + 4 + 1 + 4 = 61 English names change in
all. Their `component_ids` are empty, so a later rename of a part does not reach them: it
must be repeated in the merged day's row. Two Armenian names change: April 24's, above,
and `apostles_ananias_matthias_barnabas` (`Մատաթիայ … Սիղուանոսի` for the source's
`Մատթէի … Սիւղիանոսի`), which follows the print (p538.001–004), not the Companion alone.

## 1. Factual — the English contradicts the Armenian

| Day | Source (English) | Source (Armenian) | Served |
|---|---|---|---|
| Aug 4 (Council of Ephesus) | `… of Ephesus (AD 341)` | `… (431 թ.)` | `… (AD 431)` |
| Pentecost | `PENTECOST (Fifteenth day of Eastertide)` | `ՀՈԳԵԳԱԼՈՒՍՏ (Պենտեկոստէ՝ յիսներորդ օր ի Զատկէն)` | `PENTECOST (Fiftieth day of Eastertide)` |
| Dec 9 (Conception of the Theotokos) | `Feast day` | `Պահք` | `Fast day` |

**Ephesus.** The Third Ecumenical Council met at Ephesus in **431**. `341` is a digit
transposition, and the source's own Armenian gives `431 թ.` on the same day.

**Pentecost.** `յիսներորդ` is *fiftieth*. Three independent confirmations: the Armenian;
the arithmetic (the day is Easter + 49, and the source's own Eastertide count reaches
`Forty Ninth day of Eastertide` the day before); and the word *Pentecost* itself, from
Greek for "fiftieth". `Fifteenth` is wrong on all three.

**Pentecost+7.** English's own raw text is byte-identical to Pentecost+14's — both read
`Second Sunday after Pentecost` — on the theory that Pentecost itself is implicitly the
first Sunday, so the count floors at 2 and never states a "First Sunday after Pentecost"
at all. The Armenian disagrees with that theory on its own terms: it numbers these Sundays
`Ա/Բ/Գ...` (First/Second/Third...) straight through, never repeating a number —
`Ա կիւրակէ զկնի Հոգեգալստեան` on Pentecost+7, `Բ...` on Pentecost+14, confirmed against the
source's own Armenian cache and stable across every English-cached year (2001–2026, no
exceptions). The more specific statement stands: Pentecost+7 is now `First Sunday after
Pentecost`, with its own id (`first_sunday_after_pentecost`) rather than sharing
`second_sunday_after_pentecost` with Pentecost+14.

This one had previously been resolved the other way — the observance catalog forced
*both* weeks to the single canonical `Բ` (Second), treating the English floor-at-2 reading
as authoritative and the Armenian's distinct `Ա` as a spelling variant to fold away (see
`tests/test_language.py`'s now-renamed `test_first_and_second_sunday_after_pentecost_
ordinals`, and `dev/observance_ids._RECURRING_OBSERVANCES`'s now-removed
`second_sunday_after_pentecost` entry, which had declared the twice-a-year recurrence "by
design"). Registered as
`source_corrections.first_sunday_after_pentecost_label`/`_label_hy` and regenerated by a
matching `engine._POSITION_FAMILIES` entry (the Pentecost+7 tuple floors at 1, not 2), so
the stored and overlaid labels agree, the same shape as the Illuminator/Nisibis fasts in
§5 — except here the source's OWN English is what was one-string-for-two-observances,
not just a bare generic marker.

**Dec 9.** `Fast`, mistyped `Feast` — one letter, on the same row where the source also
writes `Fiest of the Conception`. Three independent confirmations:

- `Feast day` appears on **no other date** in the 9,861-day English corpus. A genuine
  marker meaning "this is a feast" would not be unique to one December day in a calendar
  this dense with feasts.
- It appears only on **Mon, Tue, Wed and Fri**, and is absent on Thu and Sat (16 of 16
  either way; Sunday is claimed by the Advent Sunday count). That is the Advent-fast
  weekday set. It cannot be describing the feast: Dec 9 is the same feast every year, so a
  feast marker would appear on Thursdays too. It tracks the **fast**.
- The source's own Armenian for the component reads `Պահք` — *fast*.

The third witness is the one the catalog surfaced. Consolidating display text onto one
id-keyed entry put `Feast day → Պահք` and `Fast day → Պահք` side by side, which is how a
seven-year-old typo became visible.

None of these three errors varies by year, so none could have been found by comparing
years — only by reading the source against itself.

## 2. Grammatical — the Armenian settles the sense

| Source | Served | Armenian, and what it shows |
|---|---|---|
| `… and the poor mans John and Alexis` | `… the poor men …` | `կամաւոր աղքատացն` — plural. (Since 2026-12-23 `the Voluntary Poor`: see the answered questions below.) |
| `… deacons and many faithfuls` | `… many faithful` | `ժողովրդոցն` — the people; `faithfuls` is not an English plural. |
| `Gregory of Theologian` | `Gregory the Theologian` | `Գրիգորի Աստուածաբանին` — Gregory **the** Theologian. |
| `Saint Patriarchs Barlaam, …` | `Saints Patriarchs …` | `Սրբոց հայրապետացն` — plural. |
| `Saint Virgins Juliana and Basilla` | `Saints Virgins …` | `Սրբոց կուսանացն` — plural; and the source itself writes `Saints Virgins Nune and Mane` on other days. (Since 2026-12-23 `Holy Virgins Juliana and Basilla`, the wording of their packed days: see the answered questions below.) |
| `Clement the Bishop Rome` | `Clement the Bishop of Rome` | A dropped preposition. |
| `… and other Nicholas the Bishop …` | `… and the Other Nicholas …` | `միւս Նիկողայոսի` is "**the** other Nicholas" — the English capitalized `Other` (correctly treating it as part of how this second Nicholas is distinguished from the first) but dropped the article the Armenian states. |

## 3. Mechanical slips

| Source | Served | Why |
|---|---|---|
| `… and Saints Saints Jacoc and Themistocles` | `… and Saints Jacoc …` | The word typed twice. |
| `Saints St. Aret and His Companions …` | `Saints Aret …` | Two titles stacked on one name. (Since 2026-12-23 `Sts. Arethas (Aret) …`.) |
| `Discovery of the Holy Cross.` | `Discovery of the Holy Cross` | A trailing period no other component carries; the Armenian `Գիւտ խաչի` has none. |
| `Begining of the Fast` | `Beginning of the Weekly Fasts` | Plain misspelling; the rest of the change is the §6 disambiguation. |
| `… Ignatius the Bishop of Antiosh …` | `… of Antioch …` | Ignatius of **Antioch**. |
| `Fast day, Remembrance of the Ten Virgins` | `Fast day — Remembrance of the Ten Virgins` | The day's fast marker comma-joined into the commemoration. The source's own Armenian for that day separates the two with the component separator, as does its English on all 2,139 other fast days. |
| `Fiest of the Conception …` | `Feast of the Conception …` | Long-standing scrape typo, now folded in the same place as the rest. |

## 4. One saint, two spellings

The source refers to the same person two ways. Each is folded to the form the source uses
more often, which is also the standard English one.

| Minority form | Majority form | Same person? |
|---|---|---|
| `Phillip` (the Apostle, and Eugenia's father) | `Philip` | Yes — `Փիլիպպոսի` in both Armenian renderings. |
| `Nicolas` (of Myra) | `Nicholas` | Yes — `Նիկողայոս` throughout. |
| `Gregoris` (Catholicos of Aghvank) | `Grigoris` | Yes — `Գրիգորիսի`. The repo already folded a third spelling, `Grogoris`. |

These three are the most debatable corrections here: `Phillip` and `Nicolas` are both
legitimate English spellings, and only the source's inconsistency argues against them.
Each is a one-line revert if the preferred form is the other one.

## 4b. One name, two spellings — in Armenian

The same policy as above, applied to `language="hy"`. The source's Armenian varies its own
spelling across years, and `dev/fetch_translations.py` pairs each English name with the
Armenian of **one** representative day — so whichever day it sampled decides what ships,
for every occurrence of that name. That is a coin flip, not a decision.

The engine serves the form the source uses **most often**, and `dev/audit_hy_variants.py`
is what makes that checkable: it counts every witness in `dev/reference_data_hy/` and
reports any catalog entry serving a minority spelling.

| Name | Source publishes | Served |
|---|---|---|
| Presentation of the Theotokos | `Ս. Աստուածածնի` ×4, `ս. Աստուածածնի` ×2, `ս.Աստուածածնի` ×1 | `Ս. Աստուածածնի` |
| Fast of the Catechumens | `Առաջաւորաց` ×8, `Առաջաւորի` ×2 | `Առաջաւորաց` |
| Sundays after Nativity | `զկնի Ս. Ծննդեան` ×9, `զկնի Ծննդեան` ×1 | `զկնի Ս. Ծննդեան` |
| Days of Great Lent | `Մեծի պահոց` ×40, `Մեծի Պահոց` ×1 | `Մեծի պահոց` |

Only the first was wrong: the catalog was serving `ս.Աստուածածնի` — lowercase, and missing
the space after the abbreviation dot — on **every Nov 21**, because that 1-of-7 day is the
one the pairing sampled. Fixed by folding the two Presentation ground-truth rows into one,
after which the pairing's own vote picks the majority. The other three were already
correct, and are listed here so they are not "fixed" into the minority form later;
`dev/hy_discrepancy.py` classifies them `DOMINANT_FORM` rather than counting them against
the accuracy ratchet.

`Ը օր Զատկի. Կրկնազատիկ` belongs to the same family and is worth naming, because it looks
backwards: the source writes the Octave of Easter as one component with a period twice, and
splits it into two with an em-dash once. The period is the dominant form, so that is what
ships — reproducing the single em-dash day would be serving the minority.

### Known gap: `Նաւակատիք` on Holy Saturday

The source's Armenian ends Holy Saturday with a trailing `— Նաւակատիք` (the vigil) that its
English does not have. Resolution is driven by the English components a day has, so the
note has nothing to attach to and is dropped — every Holy Saturday.

Gluing it onto the eve's name does not work, and the source says why: when Holy Saturday
coincides with the Annunciation (2007-04-07) it prints `Նաւակատիք` **last**, after the
Annunciation, not beside the eve. It is a day-level component in its own right.

Expressing that needs an observance that exists in only one language — a design change, and
properly part of Phase 3, where ids come from storage rather than from reverse text lookup.
Until then it is counted as an `OMISSION` by `dev/hy_discrepancy.py` rather than hidden.

## 5. Position labels

Registered separately, in `POSITION_LABEL_FIXES`, because they are calendar labels rather
than commemorations: a stray trailing period on `the Fast of Nativity.` (4 occurrences, on
Jan 1, against 25 clean ones), two comma-for-period variants of `Great Lent. Sunday of …`
(1 occurrence each against 25, on the Second and Sixth Sundays), and one wrong ordinal
word — 2008-04-07 reads `Thirteenth day of Eastertide` where the count is 16, pinned by its
own neighbours (Apr 5 is `Fourteenth`, Apr 8 `Seventeenth`). That last is scoped to its
single date, since `Thirteenth day of Eastertide` is correct on every other year's
Easter+12.

Also folded, for casing: `PRESENTATION of the Holy Mother of God to the Temple`, which the
source shouts in 19 of 26 years and title-cases in the other 7.

### The Great Lent Sunday family, completed

The comma-for-period fix above resolves the Second and Sixth Sundays' own minority source
variant, but the connector chosen for the family — a colon before the named-Sunday half
("`Second Sunday of Great Lent: Sunday of the Expulsion`") — was applied to the Third,
Fourth and Fifth Sundays too, none of which has a comma/period disagreement of its own: it
is a family-consistency choice, not a per-Sunday self-contradiction. The Sixth Sunday
("`… Sunday of the Advent`") was the one left out, because unlike the other five it is a
hardcoded `engine._POSITION_FAMILIES`/`_POSITION_IDS` template rather than table-stored
text, so a TSV-only edit could not reach it — unlike the other five, changing it needed an
`engine.py` edit alongside the review-row edit. Done now, for the same family-consistency
reason as the other five.

### Fifth Sunday of Eastertide

The source's own text for this Sunday is bare `Fifth Sunday` / `Ե կիւրակէ` — no
self-contradiction to appeal to, since both languages are equally terse. The correction
matches it to the rest of its own family instead: the Third, Fourth, Sixth and Seventh
Sundays of Eastertide are all named `Nth Sunday of Eastertide (…)`, and the Third and
Fourth already carry this same "add `of Eastertide`" repair. Armenian is given a matching
qualifier, `Ե կիւրակէ զատկական` (`zatkakan`, "paschal/of Easter") — a new qualifier, not a
repair to a self-contradiction, since the source's Armenian for this family never states
one either way.

### The Assumption family's definite article

`the Fast of Assumption`, `Nth day of Assumption` (the ninth/octave day) and the Third and
Fourth Sundays of Assumption were the family's holdouts against `the`, against `the Fast of
the Transfiguration`/`the Fast of the Holy Cross` (the sibling fasts), the family's own `Nth
day of the Assumption` (days 2–7), and the family's own Second and Fifth Sundays (`Nth
Sunday of the Assumption`). Normalized to the article everywhere in the family — the same
family-consistency reasoning as the Great Lent Sunday connector above, not a
self-contradiction in any single row. The engine's own comment on the Sunday split had
called the source's alternation "inconsistent, but deterministic in the offset" and chosen
to reproduce it exactly; this corrects that choice.

### The Transfiguration family's definite article

`Eve of the Fast of Transfiguration`, `Second`/`Third day of Transfiguration` and the
Second–Seventh Sundays (`Nth Sunday of Transfiguration`) were missing the article every
sibling fast/day/Sunday family already carries: `the Fast of the Holy Cross`, `the Fast of
the Assumption`, the family's own `Nth day of the Fast of the Transfiguration` (the fast
days, already correct), and — after the fix directly below — `Nth Sunday of the Holy
Cross`/`the Assumption`. Same family-consistency reasoning as the Assumption article fix
above, not a self-contradiction in any one row. Two literals lived in `engine.py` rather
than the table (`_EVE_FAMILIES`'s Transfiguration entry and `_POSITION_FAMILIES`'s TR-anchor
day/Sunday templates) and needed an `engine.py` edit alongside the review-row edit, the same
shape the Great Lent Sunday connector fix above needed for its Sixth Sunday.

### Why զկնի can sit over both — `Sunday after Pentecost` vs `Sunday of the Transfiguration`

Four families share one construction, `{ord} Sunday <preposition> <Anchor>`, generated by
the same `_POSITION_FAMILIES` machinery on four different movable anchors (Pentecost, the
Holy Cross, the Assumption, the Transfiguration). All four render their Armenian the same
way — `<ordinal> կիւրակէ զկնի <Anchor>` — but the source's own **English** preposition and
the family's own **ordinal floor** disagree with each other family-by-family, and the
served English used to paper over that by picking one preposition (`of`) for all four
regardless. That was wrong for Pentecost and right, by accident, for the other three.

**The evidence is the floor, not the word.** `_POSITION_FAMILIES`'s ordinal-adjustment
column fixes, for each family, which ordinal the first Sunday after the anchor gets:

| Family | First Sunday after the anchor is called | Adjustment |
|---|---|---|
| Pentecost | **First** Sunday after Pentecost (Pentecost+7) | `0` |
| Holy Cross | **Second** Sunday after the Holy Cross (EX+7) | `1` |
| Assumption | **Second** Sunday after the Assumption (AS+7) | `1` |
| Transfiguration | **Second** Sunday after the Transfiguration (TR+7) | `1` |

Only Pentecost counts the way "Nth Sunday **after** X" reads in plain English: the anchor
itself is Sunday zero, and the next Sunday is truly the first one after it. The other three
skip straight to "Second" — the anchor's own Sunday is implicitly Sunday **one** of the
sequence, exactly the way `Second Sunday of Great Lent`/`of Advent`/`of Eastertide` count
(all bare genitives, no զկնի, and all confirmed exact against the source with the same
floor-1-is-the-feast-itself logic). A family that starts counting at "Second" is a family
counting Sundays **of** a season the anchor opens, not Sundays elapsed **after** a fixed
point — the Tōnats'oyts's own Eastertide/Great Lent/Advent families say exactly this with a
bare genitive and no զկնի at all.

So Armenian's `զկնի` genuinely covers both readings, and the surface word alone
does not disambiguate which one a given family means:

- **[Ա կիւրակէ զկնի] Հոգեգալստեան** — զկնի binds the *ordinal*: "the first Sunday after
  Pentecost." Floor 0. English `after` is exact.
- **[Բ կիւրակէ] [զկնի Վարդավառի]** — զկնի names the *season*: "the second Sunday of the
  [period] after the Transfiguration," counted from the feast itself as Sunday one. Floor 1.
  English `of` is exact; `after` would imply a floor the family does not use.

The source relies on the reader already knowing the liturgical laydown to pick the right
parse — genuinely ambiguous on the page, unambiguous once the ordinal floor is known. And by
the Tōnats'oyts's own habit, an **inclusive** count (a season named from its own opening
feast) is elsewhere always a bare genitive, never զկնի — Eastertide, Great Lent and Advent
all are. The three inclusive-count families using զկնի anyway (Holy Cross, Assumption,
Transfiguration) are the loose usage, and it is in the **Armenian**, not in the English this
project serves: rendering all three as `of` is not a translation of `զկնի`, it is a
translation of what the family actually counts.

**Correction applied.** Pentecost's six Sunday rows were served `Nth Sunday **of**
Pentecost` — matching neither the source's own English (`after`, confirmed on every raw
occurrence, 2001–2026) nor the family's own floor (0, i.e. `after` is exactly right).
Corrected to `after`, which now matches the source's raw text component-for-component and
needed no `engine.py` template beyond the literal word swap. Transfiguration's six Sunday
rows were already served `of`, unquestioned since the row was first registered — the same
blanket choice that made Pentecost wrong made Transfiguration right, by accident rather than
by the floor-1 argument above. Per that argument this is the one family-appropriate case
where the served English should NOT be a bare copy of the source's own preposition (`after`),
so these were left at `of` and only gained the missing article (previous section). Holy Cross
(ids
`second_sunday_of_the_holy_cross` … `eleventh_sunday_of_the_holy_cross`) and Assumption
(`second_sunday_of_the_assumption` … `fifth_sunday_of_the_assumption`) already read `of` and
needed no English change — only the Assumption id inconsistency below.

Transfiguration/Holy Cross/Assumption keeping `of` is the "second, weaker warrant" this
document's introduction names — matching how the rest of the corpus already spells the
identical construction, not the source contradicting itself — which is exactly
why it needed writing up rather than shipping as a bare `reviewed correction` boilerplate
note.

### Observance ids renamed pre-release

`second_sunday_after_transfiguration` … `seventh_sunday_after_transfiguration` (6 ids) and
`third_sunday_after_assumption`, `fourth_sunday_after_assumption` (2 ids) were minted before
the floor-1 argument above was noticed, so they say `after` even though their own served
text has always read `of` (Transfiguration: since the row was first registered; Assumption:
since "The Assumption family's definite article" above). Renamed to
`second_sunday_of_the_transfiguration` … `seventh_sunday_of_the_transfiguration` and
`third_sunday_of_the_assumption`, `fourth_sunday_of_the_assumption`, matching the served
text and the sibling Holy Cross family, which was minted correctly the first time
(`second_sunday_of_the_holy_cross`, …). The Assumption family's other two ids
(`second_sunday_of_the_assumption`, `fifth_sunday_of_the_assumption`) were already right —
only the two minted before that family's own article-normalization pass were inconsistent
with their own siblings.

CLAUDE.md's id-immutability rule ("never change an id") does not apply here: these ids had
never shipped in a tagged PyPI release, the exact window `_RETIRED_IDS`'s own comment
carves out ("Retiring was only available because the catalog's keys had never been served as
ids at this point... After that, an id here keeps meaning the same observance forever").
Retired under that carve-out, in `build_observance_catalog._RETIRED_IDS`, with the reason —
the normal declaration path, not a special case.

### Observance ids renamed in 3.0.0

These had shipped, so each rename breaks a consumer that stored the id; 3.0.0 is a major
release, and it ships the old → new map as `armenian_lectionary/data/renamed_ids.json`
(every redirect in `_RETIRED_IDS`, the 2.0.0 ones included, each resolved to the current
id). The maintainer approved them on 2026-12-24. Each id kept words the 3.0.0 name review
had rejected from its own name, so it read as a different observance than the one it
serves:

- `feast_of_dedication_of_etchmiadzin` → `feast_of_shoghagat_of_etchmiadzin` and
  `feast_of_holy_church_for_dedication_of_holy_cross` →
  `feast_of_holy_church_and_forefeast_of_holy_cross`: nothing is dedicated (*`Նաւակատիք` is
  not dedication*, above). The first also read as the cathedral's own feast,
  `feast_of_holy_etchmiadzin`.
- `theodore_the_tyron` → `theodore_the_general`: the print and the Armenian say the General
  (p467.041). `theodore_the_general` named this observance in 1.3.0 and was retired in
  2.0.0 as the source's one-day spelling (2016-02-13); 3.0.0 gives it back.
- `jacoc_and_themistocles` → `hakovik_and_themistocles`, and the packed day
  `gennaro_the_bishop_and_mercurius_with_jacoc_and_themistocles` →
  `…_with_hakovik_and_themistocles`: "Jacoc" is not a name (Յակովիկ).
- `mamas_philomenos_and_simeon` → `mamas_philectimon_and_simeon` (Փիլիկտիմոնի) and
  `demetrios_the_martyr_and_basil` → `demetrius_the_martyr_and_basiliscus` (Բասիլիսկոսի,
  p542.005): the old ids named other saints.
- `theodoron_the_martyr` → `asdvadzadour_the_martyr`, and the packed day
  `abraham_and_khoren_moneyless_and_theodoron` →
  `abraham_and_khoren_moneyless_with_asdvadzadour`: the print and the Armenian name him
  Աստուածատուր only (p548.010), and `theodoron` sat one letter from the three `theodore_*`.
- `first_day_of_advent` … `fifth_day_of_advent` are **merged** into `advent_fast_day_1` …
  `_5`. The source writes "Nth day of Advent" for "Nth day of the Fast of Advent" on Nov 21
  only (the Presentation of the Holy Mother of God in the fast's first five days), over the
  same Armenian, so two ids named one observance. Those days now serve "Nth day of the Fast
  of Advent"; the source's wording folds into the fast's rows through the five "Nth day of
  Advent" rows of `observance_name_review.tsv`, which carry no id.

The CHANGELOG's *Renamed ids* table gives the days each one changes.

### The Fast of St. Gregory the Illuminator counts its days only in Armenian

The source heads the fast's five weekdays (Pentecost+22…+26) `Ա/Բ/Գ/Դ/Ե օր Լուսաւորչի
պահոց` — *First … Fifth day of the Fast of the Illuminator* — while its English prints a
bare `Fast day`, the same two words it uses on 2,139 ordinary Wed/Fri fast days. This is
the section-1 pattern applied to a position label: the source states the same fact twice
and disagrees with itself, so the more specific statement stands.

Registered as `source_corrections.named_fast_label` and regenerated by a matching
`_POSITION_FAMILIES` entry, so the stored and overlaid labels agree. 130 days across
2001–2026, 135 including 2027.

The consequence reaches past the name. One English string standing for six observances
meant no consumer could tell them apart by text, and the engine carried a date-scoped side
channel purely to recover the distinction for its own Armenian resolution — the only
exception to "an observance is identified by its display text". Saying in English what the
source already says in Armenian retired that channel, and the catalog's English became a
key rather than a hint.

The Armenian confirms the repair rather than merely permitting it. The old hand-declared
block could attest days 1, 2 and 4 directly and constructed 3 and 5 by analogy; once the
English was specific enough to pair against, the scrape yielded all five, and days 3 and 5
matched the constructed forms exactly.

### The Fast of the Prophet Elijah is Mon–Fri, not Mon–Sat, and keeps its own count

Unlike the Illuminator and Nisibis fasts, the Prophet Elijah fast's own source text is not
a generic, undifferentiated `Fast day`: the source counts these days `Nth day of Pentecost`
/ `Ն օր Հոգեգալստեան` in both languages, a real (if unspecific) count. Two consequences
follow from that difference:

1. **The rename keeps the count instead of replacing it.** The Illuminator/Nisibis
   pattern — `Nth day of X` in, `Nth day of the Fast of <saint>` out, discarding the season
   word entirely — was applied to Elijah too, but discarding `Pentecost` there throws away
   real information the other two fasts never had to begin with. Elijah's rename now reads
   `Nth day of Pentecost (Fast of the Prophet Elijah)`, keeping both. (Armenian: `Ն օր
   Հոգեգալստեան (Եղիական պահոց)`.) The parenthetical, not the `—` component separator, is
   deliberate: the separator is reserved for joining genuinely distinct top-level
   observances (each with its own id), and this is one observance under a fuller name, not
   two.
2. **The fast is five days, not six.** The source marks each of Mon–Fri `— Fast day` in
   English; the Saturday that follows carries no such marker, in every sampled year
   (2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010, and 2014/2015/2018/
   2021–2026 spot-checked) — it is a bare `Seventh day of Pentecost`, with no fast
   reference in either language. The engine used to rename that Saturday into the fast
   anyway, on the same `_POSITION_FAMILIES` window as the other five days. Narrowing the
   window to offsets 1–5 (Mon–Fri) stops that: the Saturday is now served by the validated
   table alone, exactly as the source states it, and is declared as a decline the position
   rule does not attempt (`dev.observance_ids._DECLINED_POSITION_LABELS_EN`) rather than
   left as a silent rule/source mismatch.

The `seventh_day_of_pentecost` id is unaffected — same observance, corrected text, not a
retirement: the Saturday did not stop being served, it stopped being mis-renamed.

### The Assumption family states its own name

The Assumption's own feast row has always read `ASSUMPTION OF THE HOLY MOTHER OF GOD` /
`ՎԵՐԱՓՈԽՈՒՄՆ Ս. ԱՍՏՈՒԱԾԱԾՆԻ` — both halves of the name, in both languages. Its fast and
octave never did. The fast's five days and eve carried only the `Աստուածածնի` (Mother-of-God)
half in Armenian and never `Վերափոխման` (Assumption) at all; the octave days and the
following Sundays had exactly the opposite gap, carrying only `Վերափոխման` and never
`Աստուածածնի`. English told the same half-story: the fast read `the Fast of the Assumption`,
the octave and Sundays `the Assumption`, neither ever `of the Holy Mother of God`.

Not a self-contradiction in any one row — each half was terse rather than wrong, the same
"too terse to contradict itself" shape as the article fixes above. The correction states
the observance's own full name, `Assumption of the Holy Mother of God` /
`Աստուածածնի Վերափոխման` (fast: `Սուրբ Աստուածածնի Վերափոխման`, keeping the fast's own
`Սուրբ`), throughout the family — the fast's five days and eve, the octave days, and the
following Sundays — matching the main feast row rather than a sibling family, on explicit
request. `engine.py`'s three `_POSITION_FAMILIES`/rule-tuple English literals for this
family needed the matching edit, the same shape the Great Lent Sunday connector and the
Transfiguration article fix above needed for their own hardcoded templates.

### The Transfiguration family's formal name

The main feast row leads with the formal `ՊԱՅԾԱՌԱԿԵՐՊՈՒԹԻՒՆ ՏԵԱՌՆ ՄԵՐՈՅ...` (*Transfiguration
of Our Lord*) and keeps the colloquial `Վարդավառ` only as a bracketed folk-name,
`(Վարդավառ)`. Every generated position label for the same feast — the fast's eve and five
days, the day-of-Transfiguration pair, and the six following Sundays — used the colloquial
`Վարդավառի` throughout instead, never the formal term the feast names itself with. Armenian
only; English already read `Transfiguration` everywhere in the family. Folded to
`Պայծառակերպութեան`, the same case each occurrence already inflected `Վարդավառի` in
(genitive, whether governed by `պահոց` or by `զկնի`), on explicit request rather than a
self-contradiction — the source is consistent within itself throughout, just consistently
informal.

### The Fast of St. Gregory the Illuminator's own name

The fast's eve has always named the saint in full — `Eve of the Fast of St. Gregory the
Illuminator` / `Բարեկենդան սրբոյն Գրիգորի Լուսաւորչի պահոց` — but its own five days carried
only the bare `Լուսաւորչի պահոց` ("of the Illuminator's fast") in Armenian, dropping `Սրբոյն
Գրիգորի` ("of St. Gregory") entirely. English already named the saint in full on every day
(`Nth day of the Fast of St. Gregory the Illuminator`) via the section-1 English/Armenian
disagreement fix above; only the Armenian day family still fell short of the fuller
Armenian the eve had always carried.

Folded to the eve's own fuller name, restated in the `Պահ(ք/ոց) [genitive]` word order
found elsewhere in the wider Armenian liturgical corpus (e.g. `Պահք Առաքելոց`, "Fast of the
Apostles") rather than the `[genitive] պահոց` order the eve itself had used — a further,
explicitly requested word-order choice on top of the naming fix, not attested by any other
family in this corpus. `Ա–Ե օր Պահոց Սրբոյն Գրիգորի Լուսաւորչին`, the eve reading
`Բարեկենդան Պահոց Սրբոյն Գրիգորի Լուսաւորչին`. Armenian only.

### The weekly Wed/Fri fast marker's word order

`friday_fast`/`wednesday_fast` (§6c below) already carry this document's weakest warrant:
the source prints undifferentiated `Պահք` on both weekdays, so `approved_hy` was never a
reading of the source at all, "supplied by the maintainer, there being nothing to scrape."
Reordered from `[Weekday-genitive] պահք` (`Ուրբաթի պահք`, `Չորեքշաբթիի պահք`) to `Պահք
[Weekday-genitive]` (`Պահք Ուրբաթու`, `Պահք Չորեքշաբաթւոյ`, also correcting the elided
`Չորեքշաբթիի` to the full `Չորեքշաբաթւոյ`), matching the same `Պահ(ք/ոց) [genitive]`
convention as the Illuminator fast directly above — a plain editorial word-order preference
on maintainer-supplied text, on explicit request, with no source text of any kind on either
side of the change to be consistent or inconsistent with.

### The Fast of the Catechumens keeps its English and gains the Armenian name

`Առաջաւորաց պահք` is served in English as `the Fast of the Catechumens`, the usual English
name, which does not translate `Առաջաւոր` ("forerunning"). Since 2026-12-23 (maintainer,
issue #86) the eve and the five days add the name as the Armenian Liturgical Companion
spells it: `Eve of the Fast of the Catechumens (Arachavorats)`, `First day of the Fast of
the Catechumens (Arachavorats)` … `Fifth day …`, the parenthesis the catalog already uses
for `TRANSFIGURATION OF OUR LORD (Vardavar)`. The spelling is the Companion's, `ch` for
`ջ`, not the `j` of the catalog's other Eastern forms. Six rows, ids unchanged, the
Armenian unchanged. The templates in `engine._POSITION_FAMILIES` and `_EVE_FAMILIES`
carry the new text, as the Elijah fast's do.

### The fast on the Nativity octave days it reaches

The Fast of the Catechumens can open inside the Nativity octave: "when the year's letter is
Ա the octave of the Nativity takes two days into the fast, and when it is Բ one day"
(p464.003–006). With Easter on March 22 in a common year the fast opens on January 12, so
January 12 and 13 are both octave days; with Easter on March 23 in a common year, or March
22 in a leap year, it opens on January 13, the octave's last day. The octave is kept there
"with office and Liturgies" (p464.006–007), so the day keeps the octave's readings and its
stored name; but
the Second Volume prints the fast as well, first: «12. Բշ. ԱԿ. պահոց։ Եօթներորդ օր
Ծննդեան» and «13. Գշ. ԲՁ. պահոց։ Ութերորդ օր Ծննդեան» (p557.011–014). Since 2026-12-23
(issue #86) both are served, the fast's day first:

| Date | Served |
|---|---|
| 2285-01-12 | `First day of the Fast of the Catechumens (Arachavorats) — Seventh day of Nativity` |
| 2285-01-13 | `Second day of the Fast of the Catechumens (Arachavorats) — Eighth day of Nativity — Feast of the Naming of Our Lord Jesus Christ` |

and the same on January 12 and 13 of 2353, 2437 and 2505: 8 days in 1924–2532, none in the
reference years. The one-day case (January 13 alone) falls in no year of the range. It is
the one place two position components stand in one name (`engine._fast_over_octave`);
elsewhere a stored position component is kept alone. The issue named January 13 only; the
print names the fast on the 12th too.

The fast's eve, its Barekendan, can fall on an octave day too, and there the Second
Volume prints it first: «11. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոցն։ Վեցերորդ օր Ծննդեան»
(p557.008–010), «13. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոց։ Ը. օր Ծննդեան եւ Թըլփատութիւն»
(p562.006–008), and «12. … Բարեկենդան Առաջաւորի պահոցն։ - Է. օր ծննդեան» (p560.026–028).
Since 2026-12-23 the eve is served first on those days, and last everywhere else:

| Date | Served |
|---|---|
| 2285-01-11 | `Eve of the Fast of the Catechumens (Arachavorats) — Sixth day of Nativity` |
| 2008-01-13 | `Eve of the Fast of the Catechumens (Arachavorats) — Eighth day of Nativity — Feast of the Naming of Our Lord Jesus Christ` |

January 11 of 2285, 2353, 2437 and 2505 and January 13 of 2008, 2160, 2228, 2380, 2391,
2475 and 2532: 11 days in 1924–2532, names only. sacredtradition.am prints the eve last on
2008-01-13 ("… — Eve of Fast of Catechumens"); the print is followed
(`engine._apply_eve_label`).

### Lazarus Saturday is not the Forty First day of Great Lent

| | Source | Served |
|---|---|---|
| en | `Forty First day of Great Lent — Remembrance of the Raising of Lazarus` | `Remembrance of the Raising of Lazarus` |
| hy | `ԽԱ օր Մեծի պահոց — Յիշատակ յարութեան Ղազարու` | `Յիշատակ յարութեան Ղազարու` |

Every Lazarus Saturday (Easter−8): 26 days in the English cache, 27 in 2001–2027, with any
coinciding feast kept after the name (2001-04-07 serves `Remembrance of the Raising of
Lazarus — Annunciation to the Virgin Mary`). The source is consistent with itself here,
in both languages, so the warrant is not self-contradiction. It is the governing print,
which this document's rules do not otherwise appeal to, and the maintainer's decision of
2026-12-16 (issue #82):

- the 1915 Տօնացոյց ends Lent's forty days on the Friday before, Easter−9, and treats
  Lazarus Saturday as outside them: it resumes on that day the Hangstean sharakan the fast
  omits (p470.090–p471.002, against p466.042–043);
- the Second Volume names the day `Ղազարու յարութիւն`, Lazarus's resurrection (p610.059),
  not by a Lenten day number;
- none of the seven Օրացոյց editions to hand (Antelias 2020–2023 and 2025, Etchmiadzin 2020
  and 2025) numbers the day, though each numbers the Fortieth day before it.

**What changed.** The Great Lent family in `engine._POSITION_FAMILIES` stops at Easter−9,
`dev/build_table.unanimous_feast` drops the label from the table
(`engine._UNSERVED_POSITION_LABELS`), and its id `forty_first_day_of_great_lent` is retired
in `build_observance_catalog._RETIRED_IDS`. The id had shipped, so a consumer that stored it
holds an id that is no longer served; the CHANGELOG names it. The readings do not change
(IR-11 governs them).

**Registration.** The source still prints the label, so the engine serving less is declared,
as in §6e: `observance_ids._DECLINED_POSITION_LABELS_EN` and `_DECLINED_POSITION_LABELS_HY`.
`dev/verify_position_labels.py` counts its 26 days under `DECLINED` (238 in all, pinned as
an equality by `POSITION_DECLINED_DAYS` in `tests/test_label_rules.py`); `hy_discrepancy`
counts the 2 cached Armenian days as `DECLINED` (`HY_DECLINED_DAYS`, 20 → 22); and the
review row keeps `source_en` with an empty id and a note saying why.

**The fast mark.** The retired id was marked `is_fast`, and it was the only component of
the day's name that was. The day keeps a fast mark: `lazarus` is now marked `is_fast` as
well as `is_comm`, like the Lenten Sundays that are both. The maintainer's decision
(2026-12-18): Lazarus Saturday is a fast day "in the sense that it's part of Holy Week,
which is a fast", so it is marked like those days. `lazarus` is served on Easter−8 only, so
the mark lands on exactly the 27 Lazarus Saturdays of 2001–2027 and nowhere else. The print
marks no day of Lent as a fast. The Etchmiadzin Օրացոյց editions print «Պահք»
on every day of Holy Week, Great Saturday included, and not on Lazarus Saturday; that
evidence is recorded here and not followed.

### The Barekendan of the Catechumens counts its Sunday from the octave (3.0.0)

| Section | Easter | First Sunday after Jan 13 | The Barekendan (Easter−70): print | Served before 3.0.0 |
|---|---|---|---|---|
| Հ | April 6 | Jan 19 «Առաջին» (p590.067) | Jan 26 «Երկրորդ» (p591.005) | Third |
| Ձ | April 7 | Jan 20 «Առաջին» (p592.064) | Jan 27 «Երկրորդ» (p593.005) | Third |
| Ո | April 14 | Jan 20 «Առաջին», Jan 27 «Երկրորդ» (p607.068, p608.007) | Feb 3 «Երրորդ» (p608.016) | Fourth |

The print numbers the Sundays after the Nativity from the first Sunday after January 13,
the end of the octave (p459.077), and the Second Volume's rows count the Barekendan of the
Catechumens in that series. In these three sections the engine served it one higher, so a
year skipped a number: Second, then Fourth, in Ո. It went on one higher on the two Sundays
after it (Easter−63 and −56), which the print does not number.

The cause was the table, not the counting rule. The Barekendan is looked up by an
Easter-band key, and bands 3 and 5 also hold the cached years of other sections, whose
Barekendan really is the Third or Fourth Sunday. The stored label is kept over the
calendar's own count wherever the two disagree, and here they disagreed. The engine's
count (`_position_label`, the `TH` Sunday family) already gave the print's number.

From 3.0.0 a stored position label of the same family with another number gives way to the
count (`engine._counted_otherwise`): an ordinal is a count over the civil year, and a
stored one that differs is a value shared with years that count otherwise. In 1924–2532
that changes these Sundays only, 177 days (Հ 60, Ձ 51, Ո 66; 59 Barekendans and their 118
following Sundays), none in 2001–2027 (the next are 2036 and 2042). The readings do not
change. The ids do: `third_sunday_after_nativity` → `second_…` on 37 days, `fourth_…` →
`third_…` on 59, `fifth_…` → `fourth_…` on 59 and `sixth_…` → `fifth_…` on 22. The other
2,672 Sundays from January 14 to Easter−56 already carried the count, and still do.

---

## 6. Disambiguation — `Beginning of the Fast` names no fast

| | published | served |
|---|---|---|
| en | `Begining of the Fast` | **`Beginning of the Weekly Fasts`** |
| hy | `Սկիզբն պահոց` | **`Սկիզբն շաբաթական պահոց`** |

(The `Begining` → `Beginning` misspelling is a separate §3 fold and was already registered.)

The only correction in this document justified by [disambiguation](#the-one-declared-exception-disambiguation)
rather than by the source contradicting itself. Both languages are equally unspecific —
`Սկիզբն պահոց` is "beginning of the fasts" and names no more of a fast than the English
does — so there is no second witness to appeal to. The four conditions:

**1. The text does not identify the observance.** The Armenian Church keeps ten week-long
fasts, Great Lent, the Fast of Advent and a weekly Wed/Fri fast. On a day headed only
"Beginning of the Fast", a reader has no way to tell which one begins.

**2. Neither language is more specific.** Unlike §5, where the Armenian counted the days
the English left bare.

**3. The calendar establishes what it is.** It falls on the **41st day of Eastertide,
always the Friday immediately after Ascension** — one day a year, in all 27 years
2001–2027. What the surrounding days do settles the rest: no day in Eastertide 1–40 carries
a fast marker at all, and days 46 (Wed) and 48 (Fri) do. So this is the end of the
Eastertide dispensation from the weekly Wed/Fri fast, and the day is itself the first
resumed fast rather than an announcement of one. The rule is published doctrine, not
inference — the Prelacy states the Wed/Fri fast is waived "during the forty days after
Easter (until Ascension)".

**4. The added words state only that.** `Weekly` / `շաբաթական` is the whole change.

Not **"after Eastertide"**, which would be false and would contradict the name it composes
with: the day is *in* Eastertide (41 of 50), and the dispensation ends at Ascension, not at
Pentecost. The served day already reads `Forty First day of Eastertide — Beginning of the
Weekly Fasts`, so the position label supplies the coordinate and the commemoration supplies
the fact.

27 days, one per year. The catalog id **`beginning_of_the_fast` does not move** — the name
changed in both languages and the identity did not, which is the property the stated-id
design exists to provide.

`lectionary_data.json` stores this component on 8 entries (`E:40` and `EB:0–6:40`), and
`observance_names_hy.json` re-keys its two entries onto the corrected English. The documented
rebuild order was run end to end from the cache and reproduces every artifact byte for
byte, with `build_table.py` self-validating at 0 wrong over 9,496 days.

This name is provisional in one direction only: it anticipates the [`Fast day`
question](#fast-day--a-name-or-an-attribute-answered) below. If the weekly Wed/Fri fasts get their
own labels, the day reads `… — Friday Fast — Beginning of the Weekly Fasts` and this
component needs no further change.

### 6b. Two named fasts the source's day labels leave unnamed

The same warrant, applied twice more — and to the same underlying complaint as §5, which
this extends rather than repeats. §5 covered the Fast of St. Gregory the Illuminator, where
the source's *Armenian* counted the days its English left bare. Two more week-long fasts
had no per-day name in **either** language:

| | Days | Source, English | Source, Armenian | Served |
|---|---|---|---|---|
| **Fast of St. James the bishop of Nisibis** | Heesnak+22…+26 | `Fast day` | `Պահք` | `Nth day of the Fast of St. James the bishop of Nisibis` / `Ն օր Ս. Յակովբայ Մծբնայ հայրապետին պահոց` |
| **Fast of Prophet Elijah** | Pentecost+1…+6 | `Nth day of Pentecost` | `Ն օր Հոգեգալստեան` | `Nth day of the Fast of Prophet Elijah` / `Ն օր Եղիական պահոց` |

Both meet the four conditions, and both are named by **the source's own eve**, which is
what keeps this a disambiguation rather than an invention:

**1. The text does not identify the observance.** Nisibis reads `Fast day` — the same two
words the source prints on ordinary Wed/Fri days. Elijah's `Nth day of Pentecost` is true
and still does not say which fast the reader is in.

**2. Neither language is more specific.** This is what separates both from §5. Nisibis is
`Պահք` in Armenian, no better than the English. Elijah's Armenian counts from Pentecost
exactly as its English does.

**3. The calendar establishes what each is — and so does the source's own surrounding
text.** Neither name is invented; each is lifted verbatim from the eve the source itself
prints on the Sunday before:

- `Eve of Fast of St. James the bishop of Nisibis` / `Բարեկենդան Ս. Յակովբայ Մծբնայ հայրապետին պահոց`
- `Eve of Fast of Prophet Elijah` / `Բարեկենդան Եղիական պահոց`

The windows are fixed independently by the cache on every year in range. Both fasts have
the identical shape, and it is the shape §5's fast already has: a Sunday eve at anchor+21,
five or six fast days, and **the saint's own commemoration closing it** — St. James of
Nisibis on Heesnak+27, the Remembrance of Prophet Elijah on the Sunday after Pentecost+6. A
fast named for the saint it ends on is not a reading of preference; it is what the
surrounding days say.

**4. The added words state only that.** The eve's own wording for the fast, carried onto
the days it opens, with the ordinal the source was already counting. Nothing else changes —
`tests/test_language.py`'s `TestNisibisFastIsNamedInBothLanguages` and
`TestProphetElijahFastIsNamedInBothLanguages` pin the eve and its days to the same fast
name in both languages, because if those ever drift apart the warrant above is gone.

**Ids do not move.** Elijah is a rename of six components the source already published, so
`second_day_of_pentecost` … `seventh_day_of_pentecost` keep their ids and only their text
changes — the property the stated-id design exists to provide, and the one 1.3.0 broke for
bahk. Nisibis is five genuinely new components and gets five new ids, minted by
`build_observance_catalog.py --mint`. The catalog rebuilds to **385 entries with 0 orphans
and 0 unused**, so nothing was stranded and nothing shipped that no day resolves to.

**Dec 9 keeps its place in the Nisibis count.** It falls inside that window in 12 of the 27
supported years, and on those years it is a day of the fast like the four around it, with
the Conception feast alongside: `Third day of the Fast of St. James the bishop of Nisibis —
Feast of the Conception of the Holy Virgin Mary by Anna`. Suppressing the day-count there
to preserve the §1 `Feast day`→`Fast day` marker would leave the ordinal with a hole in it
— `First, Second, —, Fourth, Fifth`. The §1 typo fold is unaffected and still tested: it
normalizes the raw scrape before any of this runs, and on the years Dec 9 falls *outside*
the window the corrected marker is still what the day serves.

**Ratchets: none moved.** Every difference from the source introduced here is registered,
not absorbed. English resolves through `source_corrections.named_fast_label` (the §5
mechanism, generalized to both windows) and, for Elijah, through the review rows'
`approved_en`. Armenian needed the same thing and did not have it, so
`normalize_position_label_hy` is its counterpart — the first date-scoped Armenian fold. It
required one adjustment to `source_corrections.ground_truth_hy_fixes`: Nisibis's five rows
all share the identical raw `source_hy` (`Պահք`), which a flat text→text dict cannot map to
five different `approved_hy` — that registry now skips the bare marker and leaves it to
`normalize_position_label_hy` alone, the same way `POSITION_LABEL_FIXES` already declines
the analogous English case. `HY_CONTRADICTION_CEILING` stands exactly where it did (3);
`HY_DOMINANT_FORM_CEILING` moved 4→7, not from a new defect but because the five new
Nisibis representative dates gave `dev/fetch_translations.py` three more Dec 9ths, each
surfacing the already-registered Ս./ս. capitalization variant on the Conception feast on a
day the cache had never sampled before.
`dev/verify_position_labels.py` reads `MISMATCH 0 / EXTRA 0 / 0 LOST`, and
`dev/observance_discrepancy_report.py` `0 contradictions`.

---

### 6c. The weekly fast, split by weekday

| | Source | Served |
|---|---|---|
| en | `Fast day` | **`Wednesday Fast`** / **`Friday Fast`** |
| hy | `Պահք` | **`Չորեքշաբթիի պահք`** / **`Ուրբաթի պահք`** |

1,401 days — 703 Wednesdays, 698 Fridays.

**This is the weakest-evidenced change in this document, and it is the only one with no
source witness of any kind.** Every other entry above — including §6 and §6b, which already
stretch the rule — rests on something the source itself says somewhere: the other language,
another year, an eve, a companion feast. Here there is nothing. The source prints the same
two words on both weekdays, in both languages, on all 1,401 days, and nowhere indicates
which. The warrant is the calendar alone.

Against the four conditions:

**1. The text does not identify the observance.** `Fast day` is the same string the source
uses for Holy Week and for the Fast of Prophet Elijah — 324 further served days, where the
fast is the season rather than the weekday.

**2. Neither language is more specific.** Emphatically: `Պահք` is one word.

**3. The calendar establishes what it is.** The day is the weekly Wednesday or Friday fast,
and which one it is follows from its date. This is the condition the change actually rests
on, and it is doing more work here than anywhere else in the document — everywhere else,
condition 3 corroborates a name the source supplied, and here it *is* the name.

**4. The added words state only that.** One weekday name.

**Scope is the whole risk, so it is drawn narrowly.** The split claims only the terminal
Wed/Fri fallthrough. Three cases are explicitly excluded, each because the marker there
means something other than "it is Wednesday":

- **Holy Week.** Great Wednesday and Great Friday would otherwise fall through to the
  split. Holy Week is marked on *every* one of its days, Sunday through Saturday, so the
  weekday is not the reason — an explicit `_POSITION_FAMILIES` entry heads them off and
  they keep the bare marker.
- **Any named fast.** A Wed/Fri inside Great Lent, the Fast of Nativity, Nisibis and the
  rest is a day *of that fast*; those families already precede the fallthrough.
- **Dec 9, and the 437 unsplit instances.** The source itself prints the marker alongside
  its own day count — `Second day of the Fast of Prophet Elijah — Fast day` — and the
  second component is not redundant with the first. Those are untouched.

**108 of those 437 are a known loose end, not a settled exclusion.** Four days a year — the
Wednesday and Friday of the Assumption octave (`Fourth`/`Sixth day of the Assumption`) and
the two post-Ascension Eastertide ones (`Forty Sixth`/`Forty Eighth day of Eastertide`) —
carry the marker on a Wed or Fri that is inside **no** named fast. Those are the weekly
cycle showing through a day count, and the argument that splits the other 1,401 applies to
them unchanged. The tell is that the source marks *only* those two weekdays of each octave:
the Assumption octave's Monday, Tuesday, Thursday and Saturday have no marker, while the
genuinely seasonal Fast of Prophet Elijah is marked on all five of its weekdays. They are
left alone here because this change is confined to the generated position label, and on
those days the position slot is already held by the source's own day count in stored table
text — rewriting that is a different operation with a different blast radius, and it is
recorded under the open questions rather than done quietly.

**Settled in 3.0.0 by inferred rule IR-25** ([inferred-rules.md](sources/inferred-rules.md#ir-25);
maintainer's decision of 2026-12-24, option a′). It orders how a fast is marked: a named
fast or Lent stands through any feast (printed); the festal seasons lift the weekly fast;
five feasts lift it on an ordinary Wednesday or Friday; nothing else does. For these 108:

- **The post-Ascension Wednesday and Friday (Easter+45, +47)** serve the weekly fast beside
  their day count, `Forty Sixth day of Eastertide — Wednesday Fast`
  (`engine._WEEKLY_FAST_BESIDE`). The print says the fasts begin on the Friday after the
  Ascension, «Ուրբաթ. սկիզբն պահոց» (p498.005), and heads the two days with their weekdays
  (p499.045, p499.086); it does not say "fast" on them, so the mark is inferred from
  p498.005. The source (every cached year), Etchmiadzin (2014–2020, 2022–2025), Antelias
  (2020–2025) and Constantinople 2021 all mark both days «Պահք». 1,218 days in 1924–2532,
  54 in 2001–2027.
- **The Assumption octave's fourth and sixth days stay unmarked** (IR-25 tier 2). The print
  lays the nine days out as one festal cycle of three, repeated (p524.087–089), names no
  fast in them, and returns to the penitential Wednesday and Friday only after them
  (p525.028, p525.047); Etchmiadzin (2014–2020, 2022–2025) and the Companion (2025-08-20,
  08-22) mark no fast. **Against:** Antelias marks both days «Պահք» from 2022 (all eight in
  2022–2025; not in 2020 or 2021), Constantinople marks them in 2021, and sacredtradition.am
  marks them every year. So the source's marker there stays a declined component.

**One tier was naming a calendar-derived component in its own words.** `_generative_continua`
(the Fast-of-the-Assumption Wed/Fri continua tail) returned a frozen `"Fast day"` rather
than asking `_position_label`. That is the defect `build_table.unanimous_feast` exists to
prevent — a stored calendar component asserted for coordinates whose civil years disagree —
but reached from a readings tier, where nothing was checking. It was invisible while the
rule printed the same literal; the moment the weekly fast learned its weekday, those 16
summer Wed/Fri days both disagreed with the rule and, because the marker matches
`_POSITION_COMPONENT_RE`, suppressed the split instead of losing to it. The tier now asks
`_position_label`, so `tests/test_coordinate_index.py`'s table-vs-rule sweep covers it and
drift is impossible by construction.

**Ratchets: none moved**, on the same terms as §6b.
`source_corrections.weekly_fast_label` / `weekly_fast_label_hy` register the fold, scoped by
asking the engine which days it actually splits, so the registry cannot drift from the
behaviour. `dev/verify_position_labels.py` reads `MISMATCH 0 / EXTRA 0 / 0 LOST`,
`dev/observance_discrepancy_report.py` `0 contradictions / 9491 of 9496 exact`, and the
Armenian ceilings stand where they were (`CONTRADICTION 3`, `OMISSION 4`, `exact 412`).

**Consumer cost, stated plainly.** This rewrites `Liturgical Day` on 1,401 days. A consumer
keying rows on that string loses every one of them, which is exactly what 1.3.0 did to
bahk — 158 of 429 stored names stranded, with their curated icons and generated contexts
behind them. The ids (`wednesday_fast`, `friday_fast`) are stable across the change and the
display text is not, which is the whole argument for keying on ids.

---

### 6d. The Fast of the Holy Cross of Varag — the last unnamed fast

| | Source | Served |
|---|---|---|
| en | `Fast day` | **`{First…Fifth} day of the Fast of the Holy Cross of Varag`** |
| hy | `Պահք` | **`{Ա…Ե} օր Վարագայ Ս. Խաչի պահոց`** |

135 days — five weekdays a year, at `EX+8`…`EX+12`.

Identical in shape to §6b, and found by asking a question §6b did not: *for every
`Eve of Fast of X` the source prints, what does it call the five days that eve opens?*
Nine of the ten fast eves in `engine._EVE_FAMILIES` are followed by a named day count —
Advent, Assumption, Catechumens, Exaltation, Nativity, Prophet Elijah, Illuminator,
Nisibis, Transfiguration. Exactly one is not:

```
Eve of Fast of the Holy Cross of Varag   (eve on 2027-09-19 Sun)
      +1 Mon | Fast day — Sts. Mamas, Philomenos and Simeon the Stylite
      +2 Tue | Fast day — Sts. Virgins Febronia, Mariana and Shoushan…
      +3 Wed | Fast day
      +4 Thu | Fast day — Sts. Patriarchs Barlaam, Anthimus and Irenaeus
      +5 Fri | Fast day
```

Against the four conditions: the text does not identify the observance (1); both languages
are equally unspecific — bare `Fast day`, bare `Պահք`, confirmed in the Armenian cache (2);
the calendar establishes what it is, because **the source's own eve names the fast on the
Sunday immediately before** (3); and the served wording is that eve's, carried onto the days
it announces, with the ordinal the other nine fasts already use (4).

The Armenian follows the shape every other fast in the catalog uses — `{ordinal} օր <fast>
պահոց` — over the attested `Վարագայ Ս. Խաչի` from the eve (`Բարեկենդան Վարագայ ս. խաչի`) and
the feast (`Տօն Վարագայ ս. խաչի`).

Capitalized, where those two rows print lower-case `ս. խաչի`. This is a **fast** label, not a
copy of the feast's name, and every other fast in the catalog capitalizes the saint or feast
it is named for — the Exaltation fast is `Ա օր Ս. Խաչի պահոց` over the same two words, and
Nisibis is `Ա օր Ս. Յակովբայ Մծբնայ հայրապետին պահոց`. Following the eve's casing would make the Holy Cross the
one saint capitalized in one fast label and not in another, on nothing but which row the
string was lifted from. The witness is preserved where witnesses live: `source_hy` in the
review TSV still records exactly what the source printed.

**This was also a defect in §6c, not merely a gap.** Two of the five days are a Wednesday and
a Friday. With no family claiming them they fell through to the weekly split and were served
as `Wednesday Fast` / `Friday Fast` — days *of a named fast*, labelled as the ordinary weekly
one. §6d removes 54 such days from the split (1,455 → 1,401) and names 81 more that were
bare, which is why the position generator's residue drops from 208 to 130 and `matched` rises
by 78.

**Ratchets: none moved.** `MISMATCH 0 / EXTRA 0 / 0 LOST`, `0 contradictions`, and the
Armenian ceilings unchanged at `CONTRADICTION 3 / OMISSION 4 / exact 412`.

---

### 6e. The bare fast marker is not served

| | Source | Served |
|---|---|---|
| en | `Great Thursday — Fast day — Remembrance of the Last Supper` | `Great Thursday — Remembrance of the Last Supper` |
| hy | `Դ օր Վերափոխման — Պահք` | `Դ օր Վերափոխման` |

437 days in English, 18 in the Armenian cache. **This is an omission, not a correction** —
the only entry in this document where the engine serves *less* than the source prints and
nothing about the source is wrong. It belongs with §9's declared additions and its mirror,
the declined civil New Year: the engine departs from the printed string, so it is declared.

**Why it is not a loss.** The marker is an attribute of the day wearing a name's clothes.
On every day that has any other name it only restates what the rest already establishes —
`Great Thursday` is inside Holy Week, `Third day of the Fast of Prophet Elijah` is a day of
a fast — and nothing downstream needs the string to know it. Whether a day is a fast is a
function of the date, and this engine computes the date; it was never a fact only
sacredtradition.am knew. The evidence that the marker is not identity is in the readings:

| Day | Name | Readings |
|---|---|---|
| 3 Tue | Third day of the Assumption | **B** |
| 4 Wed | Fourth day of the Assumption — ~~Fast day~~ | **C** |
| 5 Thu | Fifth day of the Assumption | **A** |
| 6 Fri | Sixth day of the Assumption — ~~Fast day~~ | **B** |
| 7 Sat | Seventh day of the Assumption | **C** |

Day 3 and day 6 have identical readings; one carried the marker and one did not. Day 4 and
day 7 likewise. The marker predicts nothing about the propers, which is what a name is for.

**Where the fast IS the observance, it is still named.** On 1,388 days the weekly fast is
the whole of what the day is, and §6c names it specifically (`Wednesday Fast` /
`Friday Fast`). Nothing is dropped there. This section removes the marker only where the
day already has a name — which is exactly the 437.

**No day is left nameless.** Checked across 2001–2027: every one of the 437 has another
component. `_apply_position_label` keeps an `or label` fallback for a case that does not
occur, so the invariant cannot be violated even if the data changes.

**The family that emits it is kept.** `("E", (-6, -1), (2, 4), …, "Fast day")` still
matches — it claims Holy Week's own Wed/Fri so those days do **not** fall through to §6c's
split and get called the ordinary weekly fast. It claims and emits nothing, which is what it is for.

**The Dec 9 entry is gone since 3.0.0.** A Monday, Tuesday or Wednesday Dec 9 always falls
inside the Fast of St. James the bishop of Nisibis, so the entry only ever claimed a Friday
Dec 9 (Heesnak+19), where it emitted nothing. Such a Friday now reaches the weekly split,
and the Conception lifts the weekly fast there (IR-25 tier 3), so the day is still the
feast alone (88 days in 1924–2532: 2005, 2011, 2016 and 2022 in range), now by a stated
rule. The same tier lifts it on the Exaltation's Wednesday and Friday (the Feast of the Holy
Church, the Feast of the Holy Cross; 1,218 days, 54 in range), on February 14 on an ordinary
Wednesday or Friday (78; 2001, 2007, 2020) and on a Friday September 8 (85; 2006, 2017,
2023). The print gives no decision on those days; the engine follows Etchmiadzin, which
prints no fast on them (2016-12-09 and 2022-12-09 «† Ուր. … Յղութիւն Ս. Աստուածածնի»; the
Fridays 2017-09-08 and 2023-09-08; 2020-02-14; the Exaltation's days in every edition read),
as the Companion does. Antelias (2022-12-09, 2023-09-08, 2020-02-14, the Exaltation's days
but 2021-09-15), Constantinople 2021 and sacredtradition.am keep it. The source's bare
marker on those days is a declared decline: `DECLINED` in `dev/verify_position_labels.py`
is 296 (244 for the marker; 186 before 3.0.0), `HY_DECLINED_DAYS` 26. The Holy Week entry
stays.

**Registration, and what happened to the ratchets.** Declared in
`observance_ids._DECLINED_FAST_MARKERS_EN` / `_HY`, and every tool that counts a difference
from the source now asks:

- `dev/verify_position_labels.py` reports `DECLINED 186` on its own line; `END-TO-END`
  stays `6238/6238, 0 LOST`, because a declared decline is not a label going missing.
- `dev/observance_discrepancy_report.py` filters declines before diffing, so English is
  **unchanged**: `0 contradictions, 5 omissions, 9491/9496 exact`.
- `hy_discrepancy` already had a `DECLINED` class; it moves 2 → 20, pinned as an
  **equality** by `HY_DECLINED_DAYS` so the set cannot spread unnoticed.
- `HY_EXACT_FLOOR` is now measured as `exact + DECLINED` and is **unmoved**: 412 + 2 = 394
  + 20 = 414. A decline makes a day non-exact by construction, so counting it against the
  floor would turn a monotonic-up ratchet into a record of how much we have stopped
  serving. Paired with the equality pin, the two together are exactly as strong as the bare
  floor was.

`test_no_position_label_is_ever_dropped` still asserts **zero** dropped position labels, and
still passes — because a declared decline is no longer inside its definition of "dropped".
That test was the reason this was deferred once; the answer was to declare the omission, not
to weaken it.

---

## 7. Packed days — one line, several canons

Ids were minted per distinct display string, so a commemoration the source spells several
ways became several observances. The source prints "Sts. Cyricus and His Mother Julitta" on
one year's Jan 21 and the same plus "and Sts. Gordius, Polyeuctus and Grigoris" on
another's. `cyricus_and_his_mother`, `_2` and `_3` were one feast, and a consumer
persisting `_2` had no way to learn it.

**The Tōnats'oyts explains the varying strings itself**, in the Second Volume's preface,
**Sixth** (p.556, `grabar-ocr/corpus/book.english.md`):

> The feasts of the Saints for the most part are set down **plurally** in our Tonatsuyts
> from its original state… **which are always celebrated together indivisibly**… But when
> we mention such in this Second Volume, **we have placed only the name of the first saints
> in many places for the sake of brevity**; nevertheless… you must celebrate, along with
> the first-named saint, all the other companions following him, **and commemorate their
> names by that canon as they are set down in the First Volume**.

— `զանուն առաջնոց սրբոցն միայն եդաք ի բազում տեղիս վասն կարճելոյ բանին`
(`book.grabar.md:7683`).

That last clause is the operative one. **Each saint is its own canon**, and the First
Volume proves it: pp.460–462 sets out Anton · Theodosius and the Children of Ephesus ·
Cyriacus and Julietta · Vahan of Goghtn · Tryphon, Parsamas and Onuphrius · Athanasius and
Cyril · Gordius, Polyeuctus and Grigoris · Eugenia's household · Gregory the Theologian ·
Eugenius and companions — ten consecutive canons, each with its own propers. pp.464–465
does the same for the pre-Lent cohort, including the Atomian Generals and the Mark/Pionius
group separately.

**Why they run together.** That pool has to fit between the fixed Theophany and the movable
Fast of the Catechumens, and the gap changes length with the taregir. So each Second Volume
year-type *packs* the canons onto however many days it has, and abbreviates the resulting
line. A line like `Sts. Vahan of Goghtn, Gordius, Polyeuctus and Grigoris` is therefore a
**day**, not an observance.

So the observance is the canon and the id follows the canon:

```
approved_en:  Sts. Cyricus and His Mother Julitta — St. Vahan of Goghtn — Sts. Gordius, Polyeuctus and Grigoris
              ← "Saints Cyricus and His Mother Julitta, and Saints Vahan of Goghtn, Gordius, Polyeuctus and Grigoris"
```

Eleven rows split this way; each keeps `id` empty and says why, exactly as the comma-joined
`Fast day, Remembrance of the Ten Virgins` already did. Twelve ids retired into
`_RETIRED_IDS`, all of them minted for a packed line rather than an observance, and one id
minted for the canon the source never prints alone (`gordius_polyeuctus_and_grigoris` —
always behind Cyricus or Vahan, so `source_hy` is empty and its Armenian is stated from the
run it appears in).

### What the readings evidence settled

The propers within each former group are byte-identical, which is what made the merge look
right in the first place — and it stays informative: it says the day's readings are the
**head canon's**, which is how the packing works. It also kept two look-alikes apart.
`atom_and_his_soldiers_2` ("…and Sts. Sukiasians the Martyrs") carries those four readings
**plus six more** — Leviticus 12.6-8, Proverbs 8.22-34, Ezekiel 44.1-2, Malachi 3.1-4,
Galatians 3.24-29, Luke 2.22-40 — which are the Presentation of the Lord, on Feb 13, the
eve of Տեառնընդառաջ. And `discovery_of_relics_of` was swept in only by `_FEAST_CANON_RULES`'
crude Anton predicate (`"Anton" in c and "Hermit" in c`); disjoint readings, different feast.

### The declared pools, and what they let the reports see

`dev/observance_ids._PACKED_POOLS` enumerates the two pools by **id**, from the First Volume
pages above. A day where the source prints one head canon and the engine serves that canon
plus the others packed with it is then reported as an **EXPANSION** — the book's own
instruction, visible and ratcheted, not folded into silence. Andrew the General is in the
first pool on a different warrant: his canon is at p.527, in the Assumption cycle, but the
preface (**Seventh**) names him among the feasts that "frequently shift and are celebrated
in various and different intervals", and the source does pack him into the January run.

This is also what makes the remaining gap measurable. **The engine serves one packing per
liturgical coordinate**, and which canons the source names varies by year-type. Five English
days (and four Armenian) now report as OMISSION for that reason. They were already wrong on
`origin/main` — 2008-07-28 serves Vahan with Eugenia's household where the source prints
Vahan with Gordius — but `canonical_commem`'s deliberately crude predicates folded any two
companion sets to equality, so nothing could see it.

**The gap is name-only.** All five days already serve the correct readings, byte for byte,
because the source keys its propers to the **head canon** and does not change them when it
names more companions:

| Head canon | Readings, on every packing that begins with it |
|---|---|
| Cyricus and Julitta | Proverbs 14.1-6 · Zechariah 8.4-5 · Isaiah 60.8-9 · Hebrews 2.14-18 · Luke 9.44-48 |
| Vahan of Goghtn | Proverbs 7.1-7 · Ezekiel 12.17-19 · Romans 8.12-27 · Luke 9.23-27 |
| Anton | Proverbs 21.15-24 · Isaiah 19.19-21 · Hebrews 11.32-40 · Matthew 10.37-42 |
| Athanasius and Cyril | Proverbs 11.2-11 · Isaiah 61.3-7 · Hebrews 13.7-9 · John 16.33-17.8 |

`Sts. Cyricus and His Mother Julitta`, `… and Sts. Gordius, Polyeuctus and Grigoris` and
`… and Sts. Vahan of Goghtn, Gordius, Polyeuctus and Grigoris` all ship the same five
readings; a day headed by Gregory the Theologian instead ships his own. So closing the
omissions changes no reading anywhere.

**Where the data is.** At `cyricus_and_his:01-22`, six cached years share the key —
2001, 2004, 2007, 2009 print Cyricus + Gordius; 2015 and 2026 add Vahan. Commemorations are
not subject to unanimity (see `build_table.unanimous_feast`, which applies it to calendar
components only); they go through `modal_feast`, so the four years outvote the two and Vahan
is dropped. A table key is a liturgical coordinate shared by civil years and the packing is
not invariant across them, so the majority is the wrong rule here: under preface **Sixth**
the fuller packing is the one to keep, since naming the companions is the book's own
instruction and dropping one is not.

Four of the five days close that way, at build time, with no new source data. The fifth
(2008-07-28) has no table entry at all and falls to `second_volume_cycles.json`, which is
keyed by the year's Easter date and today stores **one** `(zone, saint_id)` per date where
it would need an **ordered list of ids**. The Second Volume states the packings explicitly,
page by page: p.588 prints *"22. Thursday. Cyriacus and Julitta, and Vahan of Goghtn, and
Gordius, Polyeuctus, and Grigoris."* The engine would render that list through the catalog
and keep the head canon's readings, which is what the source itself does.

Both are out of scope for this branch, and scoped for a later one.

> **Since replaced (2026-12).** The generator described below, up to the
> `dev/saint_schedule.py` paragraph, was replaced by the laydown build,
> `dev/build_cycles_from_laydown.py` from `docs/sources/second_volume_laydown.tsv`, and
> removed (2026-12-31); see `docs/sources/verification-verify-second-volume.md`. What
> follows is the state at the time.

**The generator no longer blocks it.** `dev/build_second_volume_cycles.py` was the reason
this was deferred: CLAUDE.md recorded that re-running it did not reproduce its checked-in
artifact, and that regenerating moved 2016-07-30 from `second-volume-cycle` to
`generative-saint`. That no longer happens. Re-running it now produces a **behaviour-neutral
superset** — 8 added entries and 1 zone change, all in the Julian-Easter `03-25` cycle, a
year-type that never occurs in 2001–2027 and so has no cached year to validate against.
Across the whole range: 0 days change tier, 0 change name, 0 change readings, and the build
is byte-idempotent.

Two things keep it that way:

- the build **refused to run without `dev/reference_data/`**. `_drop_cache_contradicted`
  was the only thing making the tier cache-consistent, and it used to return 0 silently when
  the cache was absent — shipping ~269 entries ground truth contradicts, in an artifact that
  looked exactly like a valid one. That silence is how the artifact drifted from its
  generator in the first place;
- `tests/test_second_volume_cycles.py` re-ran the build and asserted the committed file
  came back identical. It now re-runs `dev/build_cycles_from_laydown.py` the same way.

`dev/saint_schedule.py` is **still** in that state and stays on the do-not-run list:
regenerating it changes 155 days' tier or name and **72 days' readings**. Measured, not
assumed.

### Why the difference is safe to leave in the meantime

Because the packing decides the name and not the propers, and that is now asserted rather
than argued: `tests/test_observance_readings.py` takes every day whose served name differs
from the source's — 57 of them — and requires the readings still to match exactly. It passes
on all of them, `second-volume-cycle` included. Neither of the other two contracts covers
this: the raw-name tests measure names against the source and `test_full_dataset` measures
readings against the source, so each day stays individually explicable on its own axis while
the two quietly drift apart.

### Two packings the engine now gets right

- **2008-01-21**, Sargis + Atom. Both are pre-Lent cohort canons at fixed Easter offsets;
  when the Presentation blocks Atom's slot he shifts onto Sargis's, and
  `_prelent_cohort_layout` used to let the senior win and drop the junior. It now joins the
  two labels on `_OBSERVANCE_SEP`. The senior keeps the day's id and its readings, so a merge
  cannot move a reading.
- **2009-01-27**, Eugenius + Andrew the General — the floating feast of preface Seventh,
  added to the `PN`-zone schedule label so the second-volume-cycle tier serves both.

### The Armenian witness column, three times over

`dev/observance_name_review.armenian_for` looks `source_hy` up in a map keyed on the **corrected**
English, and that has now failed in three distinct ways, each erasing the column that is
supposed to be the independent witness justifying a correction:

1. correcting a name **emptied** it (the map is re-keyed by `dev/fetch_translations.py`,
   which is why it is step 1 of the rebuild order);
2. approving one name for several source strings **duplicated** it across them;
3. splitting a line into canons **synthesised** it by joining the halves' Armenian, which
   makes `source_hy` equal `approved_hy` and so registers no fold at all — leaving the
   source's glued spelling reading as a contradiction on every packed day.

Rows whose approved name contains `_OBSERVANCE_SEP` now take `source_hy` from a raw-keyed pairing
(`source_armenian_map`) instead. Scoped there on purpose: the Presentation's casing-typo
pair also shares an approved name, but for that one the approved-keyed map is better,
because it votes across every year rather than the single day the Armenian cache sampled.

### 7b. The other direction — a companion that already had its own day

§7 measures the packing gap in one direction: days where the source names **more** canons
than the engine serves (5 English, 4 Armenian, counted as `OMISSION`). The opposite
direction was not counted at all, because `EXPANSION` was written to excuse it.

The preface-Sixth warrant is *"we have placed only the name of the first saints… for the
sake of brevity"*. It licenses the engine to serve companions the source abbreviated away
— but only where the taregir left those companions no day of their own. Nothing checked
that, and the check is not something a per-day comparison can make: on the packed day the
engine's extra component is a declared `EXPANSION`, and on the companion's own day the
engine matches the source byte for byte. **Neither day is wrong. The pair is.**

`dev/audit_duplicate_commemorations.py` states the missing invariant — *a canon is kept
once per liturgical year* — and found **43** violations across 2001–2027.

Being source-independent, it is also the only check that reaches **2027**, whose 365 cached
days are empty. Five of the 43 were 2027-only.

#### The Mark/Pionius canon — fixed

23 of the 43 were one bug. `engine._PRELENT_COHORT` glued the Mark/Pionius canon to the
Atomian Generals' label **unconditionally**, on the warrant above. But that canon has a day
of its own at Easter−55, where the validated table serves it with its own propers — so the
engine kept it twice a year, seven days apart, in 23 of 27 liturgical years.

**The Tōnats'oyts settles it directly**, and not by inference from sacredtradition.am.

*First Volume p.465* sets the canon out in its own right, on its own **Monday**, a full week
after the Generals' Monday on p.464 (Isaac Parthev's Saturday and a Sunday fall between):

> **Երկուշաբաթ. սրբոցն՝ Մարկոսի եպիսկոպոսին, Պիոնի քահանային, Կիւրղի եւ Բենիամինի
> սարկաւագացն, եւ վկայիցն Աբդլմսեհի, Որմզդանայ եւ Սայենի։** … Մարգարէ Զաքար. Ը. 1 … վ. 3
> … Առաքեալն Հռոմ. Ը. 28 … վ. 39 … Աւետարան Յովհ. ԺԵ. 17 … վ. 21։

Its own tone, its own Psalm and Alleluia, its own propers. And the validated table serves
Easter−55 with `Zechariah 8.1-3 · Romans 8.28-39 · John 15.17-21` — those three readings,
verse for verse, arrived at independently of the book. The day is unmistakably this canon's.

*Second Volume* then attests the packing, in **3 of its 36** year-type calendars — and in
every one of them Easter−55 is occupied:

| Taregir | Page | Julian Easter | Generals at −62 | Easter−55 is taken by |
|---|---|---|---|---|
| **Ձ** | 593 | Apr 7 | Feb 4 | Feb 11 — the Vardanank Generals |
| **Ճ** | 597 | Apr 9 | Feb 6 | Feb 13 — the Ghevondian priests |
| **Մ** | 599 | Apr 10 | Feb 7 | Feb 14 — the Presentation of the Lord |

Year-types that name a *different* companion beside the Generals — Theodore (p.573), the
Sukiasians (pp.613, 615) — do not mention this canon at all. So the book packs it exactly
when its own day is gone, and never otherwise.

The engine originally asked a narrower question than the book's, provably equivalent in
range: Easter−55 is always the same weekday as Easter−62 — hence always the Monday the First
Volume prints — so no other cohort member can land on it and only a **fixed civil date** can
take it. Over 2001–2027 that happens twice:

| Year | Easter−55 | What sacredtradition.am prints |
|---|---|---|
| 2012, 2023 | **Feb 13** — the embedded Presentation eve | both canons, on the Generals' day |
| 2006, 2017 | free (the Generals' own slot is the blocked one) | this canon alone, on its own day |
| the other 22 | free | the Generals alone at −62, this canon alone at −55 |

The website and the book agree. The Feb 14 branch is unexercised in range but is what
taregir **Մ** describes, so `blocked` covers it too.

That hand-rolled test has since been retired: the cohort packs the canon onto the Generals
unconditionally and the general rule below takes it back off, which reproduces the table
above day for day. Serving is otherwise untouched — the Generals keep the day's id and
readings, and only a name is dropped, so no reading moves.

| | before | after |
|---|---:|---:|
| duplicate commemorations | 43 | **20** |
| Armenian days exact | 394 | **396** |
| Armenian `EXPANSION` | 4 | **2** |
| English contradictions / omissions | 0 / 5 | 0 / 5 |

#### The post-Theophany pool — fixed

17 more were one bug, and the same bug: `_PACKED_POOLS`' first pool is packed onto whatever
days the taregir leaves, and the engine served every packing whether or not the companion
already had a day.

The condition is the book's own, and it is stated three times over.

**The warrant has a second half.** Preface Sixth licenses serving the companions a line
abbreviates away — and the sentence does not stop there. It ends *"and commemorate their
names **by that canon** as they are set down in the First Volume"*, and the First Volume
sets each canon down **once**: p.461 runs *"Then the feast of Saint Anton… Then… Theodosius
and the Children of Ephesus… Then… Cyriacus and Julietta… Then… Vahan of Goghtn… Then…
Tryphon, Parsamas and Onuphrius… Then… Athanasius and Cyril… Then… Gordius, Polyeuctus and
Grigoris"*, continuing on p.462 with Eugenia's household, Gregory the Theologian and
Eugenius — ten canons, each with its own tone, psalm and four readings.

**Packing is a property of the year, not of the saints.** First Volume p.526 states the
mechanism outright — of the autumn interval, not this one: *"if the interval of eating meat
is three weeks, these are the feasts that are set down up to this point. And the fourth
Sunday becomes the Eve of the Fast of the Holy Cross… But if the meat-eating period is four
weeks, **add one week here**… And in such years, sometimes **the Apostles James and Simon,
being separated from Thomas, are celebrated on the Saturday of this week.**"* Given an extra
week, a glued triad **splits**, and the same arithmetic governs every run a movable fast
closes.

**And the book performs this exact repair by hand.** Second Volume p.574 prints the line
`Anton, and Tryphon, Barsamas and Onuphrius the hermits` — the very string the engine
served on all six `hermit_sts_tryphon_barsauma` duplicate days — then notes in the small
cursive:

> **If the year-letter is [ԹԸ] in a leap year, on this Saturday do not celebrate Anton,
> because it was celebrated under the first letter Թ after the Theophany**; but on Saturday
> celebrate Theodosius; on Monday, Kyriakos; on Tuesday, Vahan; and **on Thursday, Tryphon
> with their companions.**

Given room, it unpacks onto its own Thursday. It never prints the canon twice.

`engine._drop_owned_companions` is that condition, generalised from the one canon
`_prelent_cohort_layout` handled by hand — which no longer needs to: the cohort now packs
the Mark/Pionius canon unconditionally and this overlay removes it, so one rule serves both
cases instead of two that could drift. It runs as a per-date overlay in the
`_apply_position_label` family, because the packing is stored against a liturgical
**coordinate** that civil years disagree about, so no artifact edit could be right in every
year sharing the key. `engine._canons_with_own_day(ly)` reads the liturgical year's own
laydown off the engine's own pre-overlay output — a canon **heads** a day when it is the
first pool component that day carries — and a companion is dropped only where it is in the
head's own pool and that year gave it a day. The head is never dropped: it owns the day, its
id and its readings, so nothing but a name moves.

| | before | after |
|---|---:|---:|
| duplicate commemorations | 20 | **4** |
| days whose name changes | — | 16 |
| days whose readings change | — | **0** |
| Armenian days exact | 396 | **397** |
| Armenian `EXPANSION` | 2 | **1** |
| English contradictions / omissions | 0 / 5 | 0 / 5 |

On all 14 changed days the cache covers, **the source does not print the dropped
component** — so 12 days move from `EXPANSION` to exact, and none gains an omission or a
contradiction. Two of them get better than that: 2005-07-28 and 2016-07-28 now read
`Sts. Cyricus and His Mother Julitta — Sts. Gordius, Polyeuctus and Grigoris`, byte for byte
the source's own fuller line, which the extra Vahan had been overshooting.

#### What is left, and why each needs its own evidence

`tests/test_duplicate_commemorations.py` holds the remaining 2 as a ratchet.

#### 7c. Gordius — the packing a year-type has to state

The canon `gordius_polyeuctus_and_grigoris` never **heads** a day. It is packed onto both
of its occurrences, so there is no "own day" for `_drop_owned_companions` to detect, and
because a packed day's propers are the head canon's, the readings cannot separate them
either.

The Second Volume does speak to it — but per year-type, and **in both directions**:

| Direction | Attested at |
|---|---|
| Gordius with **Vahan**; Cyricus alone | **p.558** (Ա) · **p.587** (Ծ) |
| Gordius with **Cyricus**; Vahan a separate day beside Eugenia | **p.574** (Ը) · **p.582** (Լ) · **p.592** (Ձ) · **p.597** (Ճ) |

(An earlier draft of this section cited p.593 for the Vahan direction. p.593 carries none of
these names; the Ձ section's line is on **p.592**, and it reads *"21. Monday. Cyriacus and
Julietta, and of Gordius, Polyeuctus, and Gregory"* — the **Cyricus** direction.)

So which head absorbs this canon is **stated data, not a derivable rule**. The repair above
already reproduces the Cyricus-direction layout exactly on 2005-07-28, 2008-07-24 and
2016-07-28 — the shape was right; only two liturgical years disagreed.

**Those two are LY2009 and LY2020**, and both have Gregorian Easter **April 4** — the only
two in range. Ծ is the section whose printed Easter is April 4 (`04-04, p.586, cycle 5`), so
its civil dates carry the same weekday grid, and it states the layout outright:

> p.586, **January**: `21. Եշ. Կիրակոսի եւ Յուղիտայի։` — *"21. Thursday. Of Cyriacus and
> Julitta."* — no Gordius. The January run is cut at *"24. Sunday … Barekendan of the
> Catechumens"* after four canons.
>
> p.587, **August** (after July 11 Vardavar says to "come here and celebrate the feasts
> written below, **which are after the Octave of the Theophany**"):
> `2. Բշ. ԱԶ. Վահանայ Գողթնացւոյն,- Գորդիոսի, Պողիքտոսի և Գրիգորիսի։` — *"2. Monday. Vahan
> of Goghtn, Gordius, Polyeuctus, and Grigoris."*

sacredtradition.am prints exactly that on all four days, weekday for weekday.

An artifact edit cannot express it. January is table key `PnSaintMD cyricus_and_his:01-21`,
shared by **seven** civil years — 2003/2014/2019/2020/2025 print Cyricus **+** Gordius, only
2010/2021 print Cyricus alone — so `modal_feast` is right for five of the seven. August is
`TrSaintMD cyricus_and_his:08-02`, reached by **exactly** 2010 and 2021, unanimous with
Gordius.

So it is stated, in `engine._PACKING_OVERRIDES`, keyed by `(Gregorian Easter, head canon
id)` and applied by `_drop_owned_companions`. Keying on the **head** is what lets the
packing be withdrawn from Cyricus without disturbing the same canon under Vahan on the very
same year's August day.

**Nothing else moved.** Over all 9,861 supported days the change rewrites exactly two
strings, 2010-01-21 and 2021-01-21; `Source` stays `validated-table` on both, and **not one
reading changes anywhere in the range** — as with every member of this overlay family, a
name is dropped and nothing else. The English and Armenian discrepancy tallies are
byte-identical before and after (the reports count distinct name components, and the
component the source prints on those days is unchanged).

#### The `03-28` cycle's two conflicts with the table — both closed

Two duplicates were left standing here, both from the `03-28` cycle (2027, the only
supported year of that type — `build_second_volume_cycles._drop_cache_contradicted`, whose
validation loop was `range(2001, 2027)`, had zero cache years to test either entry against).
Neither is a packing: in both, the duplicated component is the **head** of its line, which
is why no packing rule reaches them.

`patriarchs_barlaam_anthimus_and` on 2027-07-31 (the table holds it on a late-September
Thursday, in all 26 cached years) closed with the rest of the `03-28` cycle's own matcher
defects — see 7d's transcription of the canon that governs 2027, which fixes 07-27 and
07-31 together.

`hermit_st_anton` (the second-volume-cycle tier serves it on 2027-07-24; the **validated
table** separately served it on 07-26) needed a second, separate fix: unlike 07-27/07-31,
the table's 07-26 entry was not a matcher defect in the cycle build — it is a real,
cross-year-validated table entry, built from genuine 2005/2016 ground truth, that happens
to alias onto 2027's own Monday. Closing it meant a table-collision override, not another
cycle-transcription fix. See 7e.

#### 7d. Which canon governs a civil year — `taregir_for` answers a different question

The taregir is a Julian-Easter code (`corpus/STRUCTURE.md` gotcha #1;
`dev/paschal_index.py`'s docstring states outright that "the Taregir is NOT a usable
Gregorian year-key"). It is real, correctly computed data about the *old* Julian
ecclesiastical calendar — 2027 genuinely is taregir **Ս** by the perpetual table
(`sources/great_paschal_cycle_index.csv`: `2027,Ս,Գ`) — but it is not what determines
which Second Volume section a modern, reformed-calendar civil year actually serves.

**The engine's own working design says otherwise, and the evidence proves it out.** Every
`_SOURCE_SUMMER` entry is keyed by `calculate_gregorian_easter(year)` — the served, reformed
Gregorian Easter — not by the true taregir of its cache years, and the two disagree:
2010's true taregir is **Ա**, yet the canon the engine (and sacredtradition.am) actually
serve that year is **Ծ**'s (matched because `calculate_gregorian_easter(2010) = "04-04"`,
Ծ's own printed Easter). The proof is direct: Ա's own pages (557–559) print this canon on
**July 23** (Cyricus alone) and **July 27** (Vahan + Gordius) — dates that never appear in
the served calendar at all. Ծ's pages (586–587) print **January 21** and **August 2** —
exactly what 2010 and 2021 serve, verbatim (§7c above). This is why matching by served
Easter, not by true taregir, is correct: the book's printed calendar-label ("this section's
Easter is such-and-such month-day") is being read as a movable-propers offset key, generic
across calendar systems, not as a claim about which specific Julian civil year wrote it.

**So 2027, whose served Easter is `03-28`, is governed by Է (p.571)** — the section the
`03-28` cycle already draws from — not Ս. p.571 lays the July/August pool out day by day:

> 24. Saturday. **Anthony the Hermit.** · 26. Monday. **King Theodosius, and the Children of
> Ephesus.** · 27. Tuesday. **Cyriacus and Julitta.** · 29. Thursday. **Vahan of Goghtn, and
> Gordius, Polyeuctus, and Gregory.** · 31. Saturday. **The Patriarchs Athanasius and Cyril,
> and Gregory the Theologian.** · [Aug] 2. Monday. **Eugenia the Virgin and her father.** ·
> 3. Tuesday. **Tryphon, Barsamas, and Onuphrius the Hermits.** · 5. Thursday. **Eugenius,
> Macarius, etc.**

The shipped `03-28` cycle disagrees on two of those eight days — `07-27` (ships a second
`theodosius_and_the` instead of Cyricus) and `07-31` (ships `fast_daysaint_patriarchs`, a
**September** canon, own key `ExSaintMD fast_daysaint_patriarchs:09-23`, 3 cached years,
unanimous, landed 54 days early — this is the duplicate). Both are matcher defects in the
parsed-text path (`_GENERIC` holds the singular `patriarch` but not the plural, so
"Patriarchs …" wins on a token that should have been filtered; the identity normalizes
`cyricus_and_his` to `ciricus` while the translation spells *Cyriacus* → `ciriacus`, and no
alias bridges them) — not something to fix by tuning the tokenizer, which would touch
matching across all 35 cycles and 189 pages to repair one section. Transcribed instead, the
same way as the three other long/compressed year-types: `_SOURCE_SUMMER["03-28"]` is now the
Է march above, reproducing all eight dates exactly (verified against `_summer_entries`
directly, and against the rebuilt artifact). `_drop_cache_contradicted` cannot validate it —
2027 is the only supported year of this type and has no cache — so a new, cache-independent
check (`_report_table_contradicted`) reports rather than drops any cycle entry a validated
table placement contradicts elsewhere, without deleting data it cannot verify.

  *(This corrects the earlier reading of `hermit_st_anton`, which was counted with the
  packed-companion group. It is not one: the repair above leaves it standing, because there
  is no companion on that day to drop — it needed a different fix, at the table rather than
  the cycle. See 7e.)*

#### 7e. The table's own `cyricus_and_his` slot aliases onto Է's Monday

7d fixed the **second-volume-cycle** tier's own two mismatches against p.571 (07-27,
07-31). One duplicate still stood after that fix: `hermit_st_anton`, served on both
2027-07-24 (cycle tier, correct) and 2027-07-26 (validated table, wrong) —
`tests/test_duplicate_commemorations.py`'s `MAX_DUPLICATE_COMMEMORATIONS = 1`.

This one is not a cycle-tier defect. `_lookup` (the **validated-table** tier) runs before
`_cycle_saint`, and it is the table — not the cycle — that ships Anton twice.

**Why the table is not simply wrong.** `TrSaintB["0:cyricus_and_his"]` maps to Anton's
readings, and that entry is real: it comes from `engine._zone_saint_replay`, the frozen,
mined saint order (never readings, `dev/saint_schedule.json`) replayed onto 2005's and
2016's own free summer weekdays (both Gregorian Easter `03-27`, `_easter_band() == 0`) and
validated against their ground truth by the strict cross-year build. Both years genuinely
commemorate Anton on the Monday the mining calls `cyricus_and_his`
(`reports/lectionary_disagreements.md`'s RESOLUTION note for that slot: "Mon 07-25
Anthony", both years). The table entry is correct for that year-type.

**Why 2027 collides with it anyway.** `_easter_band()` bands years by the length of the
winter post-Nativity window, with no notion of which Second-Volume canon a year actually
serves. 2027 (Easter `03-28`) happens to fall in the same band (0) as 2005/2016 (Easter
`03-27`), so `coords_for` computes the same `TrSaintB` coordinate (`"0:cyricus_and_his"`)
for 2027-07-26 as for 2005/2016's real Anton Monday — even though 2027 is governed by an
entirely different canon (Է, p.571; see 7d), whose own Monday saint is Theodosius, not
Anton:

> p.571: "24. Saturday. **Anthony the Hermit.** · 26. Monday. **King Theodosius, and the
> Children of Ephesus.**"

`build_second_volume_cycles._drop_cache_contradicted` — then the only filter that could
catch this — validated each cycle entry against the cached years of its own Easter date
(`range(2001, 2027)`); 2027 (`03-28`) has none, so it could not see the contradiction. The
`03-28` cycle correctly serves Anton on 07-24 regardless — the table simply wins first, at
07-26, before the cycle tier is ever consulted for that day.

**The fix.** `engine._TR_SAINT_ID_OVERRIDES` is a narrow, cited override — keyed by
`(Gregorian Easter md, civil MM-DD)`, in the same idiom as `_PACKING_OVERRIDES` (docs
7b) — consulted by a new `_tr_saint_identity` helper that `_summer_slot` now calls in
place of `_zone_saint_replay("Tr", d.year).get(d)`. Its one entry says that for Easter
`03-28`, civil date `07-26` is `theodosius_and_the`, not the mined `cyricus_and_his`.
`coords_for` then computes `TrSaintB = "0:theodosius_and_the"` for 2027-07-26 — a
coordinate no table entry has ever populated, since 2027 never enters
`dev/build_table.py`'s cache-year loop (`range(2001, 2027)`) — so `_lookup` finds nothing
and the day falls through to the already-correct second-volume-cycle tier, which serves
Theodosius.

**Why the override is one line, not a full replay of `_SUMMER_E`.** Overriding every 2027
summer slot with the Է march's own identities would reopen the same class of collision one
day later: 07-27 (Tuesday) is unassigned by the generic mining today, so it already falls
through to the cycle tier harmlessly — but `_SUMMER_E`'s own 07-27 identity is also
`cyricus_and_his`, and assigning it there would recompute `TrSaintB = "0:cyricus_and_his"`
and collide with the very same table entry, serving Anton a third time. The override is
therefore scoped to the exact slot that collides, not to the whole year-type's march;
extending it to a future cache-less year-type should repeat this same audit — check each
candidate override against the shipped table for a new alias before adding it — rather
than reintroducing a general replay.

**Nothing else moved.** `_TR_SAINT_ID_OVERRIDES` fires only when a date's Gregorian Easter
is `03-28`, which no cached year (2001–2026) has, so `dev/build_table.py`'s build is
untouched and `lectionary_data.json` needed no rebuild. Comparing every one of
`compute_armenian_lectionary`'s 9,861 supported days (2001-01-01..2027-12-31) before and
after the change, exactly one changes: 2027-07-26, from "The Hermit St. Anton"
(`validated-table`) to "Sts. Theodosius and the Children of Ephesus"
(`second-volume-cycle`). `dev/audit_duplicate_commemorations.py` goes from 1 finding to 0,
and `MAX_DUPLICATE_COMMEMORATIONS` drops to 0 with it.

#### 7f. Closing the companion gap 7c left open — 2027-07-29

7c left one packing unresolved: p.571's "29. Thursday. Vahan of Goghtn, and Gordius,
Polyeuctus, and Gregory" (§7d's transcription) served only the head, `vahan_of_goghtn`,
because the second-volume-cycle tier's own data (`second_volume_cycles.json`) stores one
`(zone, saint_id)` per date — no field for a companion, unlike the validated-table tier,
which stores a packed day as the whole joined string and can *drop* a companion
(`_drop_owned_companions`, `_PACKING_OVERRIDES`) but has nothing to *add* to a
single-canon cycle-tier label.

Rather than widen that schema for every march (the fix §7c scoped "for a later one"),
`engine._TR_SAINT_COMPANION_OVERRIDES` appends the companion's existing catalog text
(`gordius_polyeuctus_and_grigoris` — already minted, both `en`/`hy`, from the January
packing) at the one cited `(Easter-md, civil-date)` pair this applies to, in the same
narrow-override idiom as `_TR_SAINT_ID_OVERRIDES` (7e). Readings are untouched — they stay
Vahan's, exactly as every other packed day's readings stay the head's (see "What the
readings evidence settled" above).

**Nothing else moved.** Comparing every one of `compute_armenian_lectionary`'s 9,861
supported days (2001–2027) before and after, exactly one changes: 2027-07-29, from
`"St. Vahan of Goghtn"` to `"St. Vahan of Goghtn — Sts. Gordius, Polyeuctus and
Grigoris"`. Gordius/Polyeuctus/Grigoris are served on no other day of 2027. Pinned by
`tests/test_duplicate_commemorations.py::TestUnpackingMatchesTheSource::
test_the_companion_pack_is_closed`.

## 8. Accepted differences from the source

Not everything that differs is a defect, and three of these are the source disagreeing with
itself. They are listed here so that "we looked and decided" is on the record.

| Day(s) | Difference | Decision |
|---|---|---|
| 2003-02-13 | `Դ օր Առաջաւորի պահոց` vs `Առաջաւորաց` — genitive singular against genitive plural of the Fast of the Catechumens (1 witness against 2) | serve the majority |
| 2011-02-13 | `Ե կիւրակէ զկնի Ծննդեան` missing the `Ս.`, and `Բարեկենդան Առաջաւորի պահոցն` against 5 witnesses for `Առաջաւորաց պահոց` | serve the majority |
| Nov 21 | `ս.Աստուածածնի` / `ս. Աստուածածնի` / `Ս. Աստուածածնի` | serve the majority (§4b) |

Neither of the first two is correctable in `observance_name_review.tsv` as it stands: a row holds
**one** `source_hy`, sampled from one day, and these are what the source printed on another.
`DOMINANT_FORM` cannot group them either — it compares spacing and case, not declension or a
dropped word, on purpose. `dev/audit_hy_variants.py` is the standing check that we are
serving the majority form everywhere.

## 9. Additions — a day the English source names on no day at all

Every other correction in this document rewrites text the source printed. This one supplies
text it never printed in English, and that is a different kind of act, so it gets its own
category, its own registry and its own ratchet.

**Jan 1.** The source's Armenian prints `Կաղանդ. տարեմուտ` — *Kaghand, the turn of the
year* — and its English prints nothing. Three cached Armenian days attest it (2001, 2002,
2005) and on two of them it stands as its own component with no saint attached:

```
2001-01-01 hy:  Գ օր Ս. Ծննդեան պահոց — Կաղանդ. տարեմուտ
2001-01-01 en:  Third day of the Fast of Nativity
```

So the day reached English callers as a bare position label, and the pairing in
`dev/fetch_translations.py` — which matches whole strings when the component counts differ —
folded the Armenian into the position label's own entry: `nativity_fast_day_3` shipped
`Գ օր Ս. Ծննդեան պահոց; Կաղանդ. տարեմուտ`. A civil-date observance hidden inside a
calendar-position label, in one language only.

### What it is called, and from when

It ships as **`Blessing of the Pomegranates`** / **`Նռնօրհնէք`**, id
`blessing_of_the_pomegranates` — the *Prayer of Thanks and Pomegranate Blessing*
(`Գոհաբանական մաղթանք եւ նռնօրհնէք`), instituted by Karekin II and served at midnight at the
turn of the year in every Armenian church **since 2015**.

`_FIXED_DATE_OBSERVANCES` therefore carries a **first year** alongside each name, and Jan 1
before 2015 is its position label alone. A year gate is unusual here — the rest of the engine
is a function of the liturgical calendar, not of history — and it earns the exception because
the institution of a feast is a real, datable event, rare enough to spell out rather than
smooth over. Serving a rite before it existed is not a rounding error; it is a claim about
what the Church did in a year it did not do it.

### What happens to `Կաղանդ. տարեմուտ`

Nothing: the engine declines to serve it, and says so.

The civil New Year is what sacredtradition.am prints there in Armenian, but **the 1915
Tōnats'oyts does not carry it** — `grabar-ocr/corpus` has no occurrence of `Կաղանդ` on any of
its 189 pages, in either the Grabar or the translation. So it is the scrape's addition, not
the book's, and before 2015 the day has no observance to name.

Declining is declared, not silent: `dev/observance_ids._DECLINED_SOURCE_HY` is the mirror of
`_ADDED_OBSERVANCES` — there the engine states what the source omits, here it omits what the
source states, and both have to be registered or the accuracy ratchets stop meaning
"unexplained". The two affected cached days (2001-01-01, 2002-01-01) report as `DECLINED`
rather than `OMISSION`, pinned by `HY_DECLINED_DAYS = 2` as an **equality** for the same
reason the addition count is one.

The set holds both spellings — `Կաղանդ. տարեմուտ` and `Նռնօրհնէք` — because the reports fold
registered Armenian corrections onto the source before comparing, so the component may
already have been renamed by the time it is classified. That fold is not dead weight: it is
what will keep 2015 onward exact, since the source goes on printing the civil New Year and
knows nothing of the rite.

### How it is registered

There is no printed English to correct, so `apply_ground_truth` has no hook: the component
would read as a contradiction on every Jan 1, against a contract that requires zero. It is
therefore declared in two places and counted in a third:

| | |
|---|---|
| `engine._FIXED_DATE_OBSERVANCES` | `{(1, 1): "Blessing of the Pomegranates"}` — the only source of the mapping; `fixed_date_label()` is public so the review file, the catalog build and the verifiers enumerate it rather than keeping copies |
| `dev/observance_ids._ADDED_OBSERVANCES` | the ids the discrepancy reports may see without the source's English backing them |
| `OBSERVANCE_ADDITION_DAYS` | **an equality, not a ceiling** — exactly 12 days (Jan 1, 2015–2026; 2027 has no oracle) |

The equality is the point. An addition is excluded from the contradiction count by
construction, so nothing else in the suite would notice the overlay firing on the wrong
days. A count that drifts *either way* fails.

`engine._apply_fixed_date_label` inserts it after the position label and before the
commemoration — the order the source's own Armenian uses on Jan 1.

The bar for a future entry: the source must state the day in its **other** language, so the
addition closes a translation gap rather than expressing an opinion; and this section must
say what the served name asserts beyond what the source's text does.

### What it fixed on the Armenian side

`nativity_fast_day_3` gives up the glued note and is just `Գ օր Ս. Ծննդեան պահոց`. Because
the new row carries `source_hy = Կաղանդ. տարեմուտ` and `approved_hy = Նռնօրհնէք`,
`ground_truth_hy_fixes` folds the source spelling, which is what will keep Jan 1 exact from
2015 once the Armenian cache samples one of those years. `INTERNAL_DELIMITER` 7 → 5.

2005-01-01 is the one Jan 1 that stays a contradiction, and for a reason no row can express:
there the source glues the New Year onto the **saints** (`Կաղանդ. տարեմուտ Սրբոցն Բարսղի …`)
rather than printing it as its own component, and a review row holds one `source_hy`, not
one per year.

### The Genocide martyrs, from 2015

The mirror case: a decline, not an addition. `remembrance_of_the_armenian_genocide`,
**Remembrance of the Holy Martyrs of the Armenian Genocide** /
`Յիշատակ սրբոց նահատակացն, որք կատարեցան յընթացս Հայոց Ցեղասպանութեան …`, is served on
April 24 **from 2015**, the year of the canonization: the martyrs of 1915 were canonized on
April 23, 2015. Before 2015 no observance is served on April 24 beyond the day's own (its
place in Eastertide, Easter itself in 2011, the Appearance of the Holy Cross in 2005). The
maintainer decided this on 2026-12-27.

The reason is the Pomegranates' reason. The name is the Օրացոյցներ's name for **saints**
(the 2026-12-11 decision above), and the institution of a feast is a datable event: serving
a commemoration of saints on an April 24 before they were saints is a claim about a year,
not a rounding error. The first year is stated beside the id, as
`engine._GENOCIDE_REMEMBRANCE_FIRST_YEAR = 2015`, and `_anchor_genocide_remembrance` still
strips the note wherever the Easter-keyed table baked it, in every year; it appends it on
April 24 only from 2015.

What it declines. sacredtradition.am prints `Remembrance of the Armenian Genocide (1915)` /
`Յիշատակ Հայոց ցեղասպանութեան (1915) բիւրաւոր նահատակացն` on every cached April 24 (English
2001–2026; Armenian 2001–2011, 2015, 2018, 2019, 2022, 2023). On the **14 cached April 24s
of 2001–2014** the engine now omits a component the source prints, so the omission is
declared: `dev/observance_ids.is_declined_on` holds the date-scoped declines, keyed by id,
with the first year read from the engine. It is pinned as an **equality on the days
themselves**, in both languages: English,
`tests/test_observance_name_raw.DECLINED_BEFORE_FIRST_YEAR_DAYS` (the 14); Armenian,
`HY_DECLINED_BEFORE_FIRST_YEAR_DAYS` (the 11 the Armenian cache samples, 2001–2011; it holds
no April 24 of 2012–2014), which takes `HY_DECLINED_DAYS` from 26 to 37. Range affected:
the **91 April 24s of 1924–2014**, of which 14 fall in 2001–2027.

Readings do not change: the martyrs have no proper, and every day reads what its place in
Eastertide gives it (`docs/sources/unresolved-conflicts.md` §16).

What the calendars before 2015 print. Etchmiadzin 2013 and 2014, the two transcribed
editions from before the canonization, give April 24 its Eastertide name and readings and,
beneath them, the anniversary («98-րդ» / «99-րդ տարելից») of the Great Genocide of «բիւրաւոր
նահատակացն մերոց» of 1915, with a requiem (հոգեհանգիստ) in every church; their civil list
names the day the remembrance of the Genocide's victims. That is a commemoration of the
victims with a service for the dead, not a feast of saints, so it is not this observance.
Antelias 1967, to hand as a scan but not transcribed, was not read. Whether such a pre-2015
remembrance should be served, under its own id, is left open.

## 10. Corpus-wide consistency folds

None of these is a self-contradiction in the row it lands on — each is the source being
internally consistent (or too terse to contradict itself) and the correction matching it to
how the rest of the corpus already spells the same construction. Weaker warrant than
§§1–4b, on the same terms as §5's colon/article folds above; recorded here because they are
commemoration components, not position labels.

| Component | Was | Now | Matches |
|---|---|---|---|
| `Beheading of St. John the Forerunner (the Baptist)` | `(the Baptist)` | `(Baptist)` | Every other component naming him: `Feast of the Birth of St. John the Forerunner (Baptist)`, `Sts. John the Forerunner (Baptist) and Bishop Atanagine`, `Sts. John the Forerunner (Baptist) and Job the Righteous`. This was the one outlier. |
| `St. James the bishop of Nisibis` (all six components naming him — the eve and five fast days) | lower-case `bishop` | `Bishop` | Every other `the Bishop of <place>` in the corpus: `Clement the Bishop of Rome`, `Ignatius the Bishop of Antioch`, `Addai the Bishop of Edessa`, `Maruthas the Bishop of Marv`, `Theopemptus the Bishop of Nicomedia`, `Polycarp the Bishop of Smyrna` — all capitalize `Bishop` as part of the title. Armenian unaffected: `հայրապետին` carries no case distinction. |
| `Discovery of the Relics of St. Grigoris the Catholicos of Aghvank...` | ended at `...the Seven Herbivorous Hermits` | `..., who reposed at the Monastery of Innaknya` | The source's own Armenian, `...որք յԻննակնեայ վանսն կատարեցան`. Not a self-contradiction landing on this row so much as an outright omission of one: the earlier `approved_en` simply stopped translating partway through the sentence, dropping the closing clause entirely rather than rendering it differently. `Herbivorous Hermits` (below) stands; see the closed question below. Transliteration corrected from an initial `Innaknia` to `Innaknya`, and the trailing period dropped (the corpus does not otherwise punctuate a component as a sentence), on request. |
| `St. Gregory the Illuminator's Descent into the Pit` / `Staint Gregory the Illuminator's coming out of Pit` | `Descent`/`coming` cased to match each other (`descent`/`coming`, both lower) | `Descent`/`Coming` cased to match each other (both capitalized) | Superseded, on later explicit request, the pairing decision directly below — the pair is still cased identically, capitalized rather than lower-cased. `Staint` → `St.` and the missing article on the companion feast (from the open question this closed) stand unaffected. |

Beheading's Armenian, `Յիշատակ գլխատման սրբոյն Յովհաննու Մկրտչի`, carried the matching
outlier one row up: every other component naming this saint uses `Կարապետին`/`Կարապետի`
("the Forerunner") in Armenian, and this was the one still reading `Մկրտչի` ("the Baptist")
— the Armenian half of the same normalization the English `(the Baptist)` → `(Baptist)` fix
above already made, left undone until now. Folded to `Կարապետին`, matching
`feast_of_the_birth_of_st_john_the_forerunner`, `john_the_forerunner_baptist` and
`john_the_forerunner_baptist_and_job_the_righteous`.

The Illuminator's-Pit pair is the one case here where "match the rest of the corpus" isn't
available — there is no third example to check against — so the casing choice is a plain
editorial decision between two already-served spellings, made on explicit request rather
than found by any evidence rule above. That request has since been reversed, on a second
explicit request (table row above): the pair is capitalized again, still matching each
other.

### Palm Sunday's Armenian, `ԾԱՂԿԱԶԱՐԴ` → `Ծաղկազարդ`

The one Armenian-side fold in this section — every other row above is an English
correction. The source prints `ԾԱՂԿԱԶԱՐԴ` in full capitals but its own English for the same
day, `Palm Sunday`, is plain title case: an asymmetry between the source's two languages for
one component, not a self-contradiction of fact.

Compared against the corpus's only other consistent ALL-CAPS treatment — the eight Great
Feasts of the Lord, each shouted in **both** languages (`ASCENSION OF OUR LORD JESUS
CHRIST`/`ՀԱՄԲԱՐՁՈՒՄՆ…`, `NATIVITY AND THEOPHANY…`/`ՏՕՆ ԾՆՆԴԵԱՆ…`, `PRESENTATION…`/
`ՏԵԱՌՆԸՆԴԱՌԱՋ`, `RESURRECTION…(Easter Sunday)`/`ՅԱՐՈՒԹԻՒՆ…(Զատիկ)`, `PENTECOST (Fiftieth day
of Eastertide)`/`ՀՈԳԵԳԱԼՈՒՍՏ…`, `TRANSFIGURATION OF OUR LORD (Vardavar)`/
`ՊԱՅԾԱՌԱԿԵՐՊՈՒԹԻՒՆ…`, `ASSUMPTION OF THE HOLY MOTHER OF GOD`/`ՎԵՐԱՓՈԽՈՒՄՆ…`, `EXALTATION OF
THE HOLY CROSS`/`ԽԱՉՎԵՐԱՑ`) — Palm Sunday does not belong to that tier: its own English
confirms it, matching the pattern the other eight all follow (all-caps in both languages,
or neither). The Armenian all-caps reads as a source styling slip rather than a second,
undocumented rank marker. Folded to sentence case, `Ծաղկազարդ`, matching how every other
non-Great-Feast Armenian component in the corpus is cased (e.g. `Երկրորդ ծաղկազարդ`, "Second
Palm Sunday", already lowercases the same word mid-string).

## 11. The Armenian names against the 1915 Տօնացոյց (issue #100)

Every section above takes sacredtradition.am as the witness and catches it contradicting
itself. This one reads the 188 commemoration names we serve in Armenian (`approved_hy` of
every `is_comm` row) against the printed Տօնացոյց (Jerusalem, 1915), line by line, and where
the site's Armenian slipped and the print plainly names the saint otherwise, **the print
governs**. Ids never change.

The comparison is committed as
[`docs/sources/print-observance-names.tsv`](sources/print-observance-names.tsv): one row per
id, with the print's wording, the line ids it stands on (grabar-ocr's book-wide text, first
column), a class saying how the two differ, and, where this check changed our name, the name served
before (`was_hy`). On a joined id, one id for canons the First Volume gives apart, each with
readings of its own (most often a Second Volume row's «A, - և B»; November 25's «Գրիգորի եւ
Նիկողայոսի», p568.018, joins them with «եւ»), `canons` lists each canon's First Volume printed
day, in the print's order (seven ids; empty on the rest). `--check` fails a joined id without it. The whole-day guard (`dev/print_pass/own_days.py`) reads it,
so that a date carrying a joined id counts for each of its canons.
`python -m dev.print_pass.names` reports it and `--check` keeps it consistent
(`tests/test_print_observance_names.py`).

| Class | n | |
|---|--:|---|
| S | 48 | the same, but for punctuation, case and «եւ» |
| O | 40 | close spelling, confirmed by hand (ո/օ, ե/է, the print's ը, an inflection, a transliteration); the computed class passes real slips too, so it cannot catch one left here |
| H | 49 | the print's conventions only: «Սրբոցն», «Տօն է», «եւ այլն», our «(325 թ.)» |
| D1 | 17 | our name adds words |
| D2 | 21 | our name changes words, numbers or order |
| C | 5 | an engine composite of canons the print gives apart |
| A | 6 | not in the print |
| N | 2 | not found in the print |

The strongest warrant is the print's own colophon (p642.024–027): its editors "corrected the
spelling of the names", and list «Ղուկիանոսի փոխանակ Ղունկիանոսի, Ադրիանոսի փոխանակ
Անդրիանոսի, Պեղագեայ փոխանակ Պեղիքեայ, Տարագոսի փոխանակ Տարագրոսի, Եւգրափոսի փոխանակ
Գրաբոսի». In each of those, sacredtradition.am reproduces the form the 1915 editors replaced.

### 11a. Corrected: the print governs

Each is a discrepancy with sacredtradition.am; its Armenian (`source_hy`) stays in the review
TSV as the record of what it published. Counted on the table, the classes above are those of
the corrected names: six of them still differ from the print, five by changed words (D2) and
one by added words (D1), each for the reason in its row.

| Id | sacredtradition.am | Now | Print | Why |
|---|---|---|---|---|
| `lucian_the_priest_tarachus` | Սրբոյն **Ղունկիանոսի** քահանային եւ սրբոցն **Տարագրոսի**, **Պրոպոսի**, … | Սրբոյն **Ղուկիանոսի** քահանային եւ սրբոցն **Տարագոսի**, **Պրոբոսի**, … | p544.035–038 | Lucian is Ղուկիանոս; Ղունկիանոս is Longinus. Both spellings are in the colophon's list. |
| `menas_hermogenes_eugraphus_and_poor_men` | … Երմոգինեայ, **Գրափոսի** … | … Երմոգինեայ, **Եւգրափոսի** … | p546.024–025 (and p563.067) | Eugraphus; in the colophon's list. |
| `adrian_and_his_wife` | Սրբոցն **Անդրիանոսի** … | Սրբոցն **Ադրիանոսի** … | p527.019 | In the colophon's list. Our word order is kept. |
| `virgins_thecla_barbara_and_pelagia` | … Վառվառեայ եւ **Պեղիգեայ** | … Վառվառեայ եւ **Պեղագեայ** | p537.009–010 | In the colophon's list. |
| `apostles_ananias_matthias_barnabas` | … Անանիայի, **Մատթէի**, … Շիղայի եւ **Սիւղիանոսի** | … Անանիայի, **Մատաթիայ**, … Շիղայի եւ **Սիղուանոսի** | p538.001–004 | Matthias, not Matthew; Silvanus. Made by PR #71 (the ACHRCT wording), which agrees with the print. |
| `anastasius_the_priest_varus` | … Վարոսի, **Թէոդորիտեայ** … | … Վարոսի, **Թէոդիտեայ** … | p539.083–086 | The print's name for her. Our «որք ընդ նմա» is kept: the print's «որոց» reads as a slip. |
| `john_the_patriarch_of_jerusalem` | … եւ **հայրապետին մերոյ** Յովհաննու Օձնեցւոյն եւ **վարդապետացն մերոց** Յովհաննու Որոտնեցւոյն եւ Գրիգորի Տաթեւացւոյն | … եւ **սրբոց հայրապետացն մերոց** Յովհաննու Օձնեցւոյն, Յովհաննու Որոտնեցւոյն եւ Գրիգորի Տաթեւացւոյն | p468.091–p469.002 (and p557.041–044) | Both volumes call all three «հայրապետացն մերոց». |
| `twelve_holy_doctors_of_church` | … Ռեթէոսի, Դիոնիսիոսի, Սեղբեստրոսի, Աթանասի, … | … Ռեթէոսի **Աթենացւոյն**, Դիոնիսիոսի **Արիսպագացւոյն**, Սեղբեստրոսի **Հռովմայեցւոյն**, Աթանասի **Աղեքսանդրացւոյն**, … | p539.034–043 | The site drops the four epithets the print gives; restored in our own spellings. «Եփրեմի Խուրին Ասորւոյ» is kept (the print has it so on p549.068). |
| `318_fathers_nicea` | … երեք հարիւր **տասն եւ ութ** … | … երեք հարիւր **ութեւտասն** … | p567.086–088, p526.065–066 | The print's numeral in both volumes. Our word order and «(325 թ.)» are kept. |
| `feast_of_the_conception_of_st_mary` | … Աստուածածնի **յԱննայ** | … Աստուածածնի **յԱննայէ** | p545.082–083 | The ablative ("by Anna"), as the print has it and as our `feast_of_the_birth_of_st_mary` already says. The title «սրբուհւոյ Աստուածածնի» is kept. |
| `beheading_of_st_john` | Յիշատակ գլխատման սրբոյն Յովհաննու **Մկրտչի** | Յիշատակ գլխատման սրբոյն Յովհաննու **Մկրտչին** | p486.014–015 | The maintainer's decision (2026-12-18): the print's «Մկրտչին». This **supersedes** the fold to «Կարապետին» in §10. |
| `presentation_of_our_lord` | ՏԵԱՌՆԸՆԴԱՌԱՋ (տօն քառասնօրեայ գալստեանն Քրիստոսի ի Տաճարն) | ՏԵԱՌՆԸՆԴԱՌԱՋ (տօն քառասնօրեայ գալստեանն Քրիստոսի **Աստուծոյ մերոյ** ի Տաճարն) | p462.050–054 | The maintainer's decision (2026-12-18): «ՏԵԱՌՆԸՆԴԱՌԱՋ» is kept and the parenthetical follows the canon heading. |
| `feast_of_shoghagat_of_etchmiadzin` | Տօն **Շողակաթի Սուրբ** Էջմիածնի ըստ տեսլեան սրբոյն Գրիգորի Լուսաւորչին **— Նաւակատիք** | Տօն **Շողակաթին սրբոյ** Էջմիածնի ըստ տեսլեան սրբոյն Գրիգորի **մերոյ** Լուսաւորչին | p520.023–025 | The maintainer's decision (2026-12-20): the print's wording, without the trailing «— Նաւակատիք». That note says the Saturday is the eve of the Assumption; it is not part of the feast's name, and the print does not have it (§0, «`Նաւակատիք` is not dedication»). Served «…; Նաւակատիք» until now. |
| `feast_of_holy_church_and_forefeast_of_holy_cross` | Տօն **Սրբոյ** Եկեղեցւոյ ի **նաւակատիս Սրբոյ** Խաչին **— Նաւակատիք** | Տօն **սրբոյ** Եկեղեցւոյ ի **Նաւակատիս սրբոյ** Խաչին | p528.038–039 | The maintainer's decision (2026-12-20): the name already says the day is the Navakatik (forefeast) of the Holy Cross, as its English, «and Forefeast of the Holy Cross», does; the trailing note repeated it. Case as the print has it. |
| `remembrance_of_the_old_ark` | Յիշատակ Տապանակին հնոյ եւ տօն նորոյս սրբոյ Եկեղեցւոյ **— Նաւակատիք** | Յիշատակ Տապանակին հնոյ եւ տօն նորոյս սրբոյ Եկեղեցւոյ | p513.028, p513.030 | The maintainer's decision (2026-12-21): only the trailing note goes; the words are already the print's, but for its formula «Յիշատակ է» and a comma. The print does not have the note: the line images read «Յիշատակ է Տապանակին» (p513.028) straight on to «հնոյ, եւ տօն նորոյս սրբոյ Եկեղեցւոյ» (p513.030); p513.029, «սադուկեցւոց։», is the run-over end of the Gospel citation above it (Matt. 16:12). Served «…; Նաւակատիք» until now. |
| `eve_of_the_nativity` | Ճրագալոյց Ս. Ծննդեան եւ Աստուածայայտնութեան Տեառն մերոյ Յիսուսի Քրիստոսի **— Նաւակատիք** | Ճրագալոյց Ս. Ծննդեան եւ Աստուածայայտնութեան Տեառն մերոյ Յիսուսի Քրիստոսի | p550.001–002 | The maintainer's decision (2026-12-21): only the trailing note goes. The print heads the canon «Կանոն Ճրագալուցի Ծննդեան Տեառն մերոյ Յիսուսի Քրիստոսի», with no «Նաւակատիք». Our name keeps its «եւ Աստուածայայտնութեան» (D1, §11c): the print's next rubric keeps the vigil «յԱստուածայայտնութեան Ճրագալուցի գիշերին» (p550.003–004), and it is the vigil of a great feast, whose titles keep their modern form (§11b). Served «…; Նաւակատիք» until now. |
| `gregory_and_nicholas_wonderworkers` | Սրբոցն **Նիկողայոսի** եւ **Գրիգորի** սքանչելագործ հայրապետացն եւ միւս Նիկողայոսի հայրապետին եւ Միւռոնայ եպիսկոպոսին | Սրբոցն **Գրիգորի** եւ **Նիկողայոսի** սքանչելագործ հայրապետացն եւ միւս Նիկողայոսի հայրապետին եւ Միւռոնայ եպիսկոպոսին | p568.018–021, p621.024–027 | The maintainer's decision (2026-12-24): Gregory first, as the print names this joined day on both days it is served, November 25 and section Ս's December 5, word for word alike («Գրիգորի եւ Նիկողայոսի սքանչելագործ հայրապետացն»); so do its English and its readings (Gregory's, by IR-2). The site's order is that of the other sections' December 5 (p575.024), which is served as two ids, `nicholas_wonderworker_the_bishop` and `gregory_the_wonderworker` (IR-5's note "IR-2 applied to December 5", [inferred rules](sources/inferred-rules.md)). Only the order changes. |

Not changed, though named in the issue: `200_fathers_ephesus`. The Second Volume's rows
write «երկերիւր», but the First Volume's canon heading has our «երկու հարիւր» (p519.050–052).

### 11b. The great-feast titles: modern usage, by decision

A deliberate exception to "the print governs". The print heads these canons in its own
form; we serve the modern title (the maintainer's decision, 2026-12-18), and the table
records the print's.

| Id | Print | Lines |
|---|---|---|
| `nativity_and_theophany` | ԿԱՆՈՆ ԱՍՏՈՒԱԾԱՅԱՅՏՆՈՒԹԵԱՆ ԵՒ ԾՆՆԴԵԱՆ ՔՐԻՍՏՈՍԻ ԱՍՏՈՒԾՈՅ ՄԵՐՈՅ | p457.001–002 |
| `feast_of_naming_of_our_lord` | Ութերորդ օր Ծննդեան, եւ Թլփատութիւն Քրիստոսի | p566.058–059 (First Volume p459.044–046) |
| `annunciation_to_the_virgin` | Կանոն Աւետեաց Սրբուհւոյ Կուսին Մարիամու | p486.055–056 |
| `resurrection_of_our_lord` | ՅԱՐՈՒԹԵԱՆ ՏԵԱՌՆ ՄԵՐՈՅ ՅԻՍՈՒՍԻ ՔՐԻՍՏՈՍԻ ԶԱՏԿԻ ԿԻՒՐԱԿԷ | p483.001–003 |
| `pentecost` | ԳԱԼՍՏԵԱՆ ՀՈԳՒՈՅՆ ՍՐԲՈՅ …, որ ասի Պենտեկոստէ, այսինքն, յիսներորդ օր ՚ի Զատկէն | p497.001–005 |
| `transfiguration_of_our_lord` | ՊԱՅԾԱՌԱԿԵՐՊՈՒԹԵԱՆՆ ՔՐԻՍՏՈՍԻ ԱՍՏՈՒԾՈՅ ՄԵՐՈՅ Ի ԹԱԲՈՐ ԼԵՐԻՆՆ ՎԱՐԴԱՎԱՌԻ ԿԻՒՐԱԿԷ | p515.001–004 |
| `eve_of_fast_of_transfiguration` | Բարեկենդան Վարդավառի պահոցն | p512.072–074 |

### 11c. Kept, though they differ from the print

Every other D1, D2, C, A and N row keeps its name; the table's `note` says why for each. In
short: our additions name which saint or fast is meant (James «Տեառնեղբայր», Simeon «որ
խաչեցաւ յԵրուսաղէմ», «Մծբնայ հայրապետին») or what a vigil keeps (the Nativity eve's
«եւ Աստուածայայտնութեան», from the print's next rubric, p550.003–004; the eve lost only
its trailing «— Նաւակատիք», §11a), give a Sunday's popular name (the Lenten
Sundays, Green and Red Sunday), or mark a modern commemoration (the national feast of the
Translators); the D2 rows differ by word order or by a modern title; the composites are
the engine's packed days (§7); of the six A rows, the Genocide remembrance is modern, Great
Tuesday, Thursday and Friday are only day headings in the print, the print's rubrics mention
the dead without naming a commemoration, and it names no Barekendan for the Illuminator's
fast; and the print names neither the prophet Elijah's commemoration nor Mijink.

Spelling-only rows (O) keep our spelling; a row corrected under the colophon takes the
print's spelling throughout (Lucian's row also takes «Պրոբոսի», which the colophon does not
list). So
`eustachius_his_wife_theopista` keeps «Նեքտարինեայ» against the print's «Նեկտարինեայ»
(p536.028), two transliterations of one Greek name, like «Յակովբայ»/«Յակոբայ», and keeps
«Եւստաթէոսի», which its English (Eustathius) follows, against the print's «Եւստաքէոսի».

**Longinus the centurion keeps «Ղունկիանոսի»** (`longinus_the_centurion_joseph`). The print
writes him «Ղուկիանոսի հարիւրապետին» (p538.067–068), the spelling its colophon puts for
«Ղունկիանոսի», but nothing else consulted confirms that form for the centurion:

| Witness | The centurion | Lucian the priest |
|---|---|---|
| Տօնացոյց 1915 | «Ղուկիանոսի հարիւրապետին» (p538.067) | «Ղուկիանոսի քահանային» (p544.035); the Callistratus canon still «Ղունկիանոսի քահանային» (p512.003) |
| its colophon | — | «Ղուկիանոսի փոխանակ Ղունկիանոսի» (p642.025), naming no saint |
| Antelias Օրացոյց 2020–2023, 2025 | «Ղունկիանոսի հարիւրապետին», every year (2025 text, line 5350) | «Ղունկիանոսի» (line 5872) |
| Etchmiadzin Օրացոյց 2025 | «Ղունկիանոսի հարիւրապետին» (text lines 5003, 6662) | «Ղունկիանոսի» (lines 5476, 6768) |
| sacredtradition.am | «Ղունկիանոսի» | «Ղունկիանոսի» |
| grabar-ocr corpus | its translation of p538.067 reads "Longinus the Centurion"; GLOSSARY has no entry | "Lucian the Priest" |

The Etchmiadzin Օրացոյց of 2020 has no text layer for these days. So the print stands alone
for the centurion, and its editors' correction, which names no saint, reads as applied once
too often. Lucian's fix (§11a) stands on the print's own two lines and the colophon; the
calendars keep the older spelling for him too, which is the slip the 1915 editors corrected.

## Open questions — NOT corrected

These are recorded in `dev/observance_name_review.tsv` with `status = review`. The source stands
as published until someone who reads Armenian decides. Enter the preferred English in the
`approved_en` column of that file.

None is still open.

Answered on 2026-12-23 (maintainer), and served:

| Component | Served now | Question |
|---|---|---|
| `Saint Virgins Juliana and Basilla` and the two packed days that begin with them | `Holy Virgins Juliana and Basilla` on all three (`Holy Virgins Juliana and Basilla, and Sts. Abraham and Khoren, …`; `Holy Virgins Juliana and Basilla, and Holy Virgins Indes and Domna, …`) | Their own day read `Sts. Virgins`, the packed days `The Holy Virgins`, over the same Armenian head (`Սրբոց կուսանացն Յուլիանեայ եւ Վասիլուհւոյ`). One wording, as `Holy Virgins Indes and Domna`. |
| `Saints Aret and His Companions …` | `Sts. Arethas (Aret) and His Companions, …` | `Խարիթեանցն` is the group named after its leader, **Arethas** of Najran (524), the city's governor: «Խարեթաս կամ Արեթաս» in the Armenian martyrology (Awgerean, Venice 1810). `Aret` is his modern Armenian name (`Արեթ`, the governor of `Նեհրան`, 168.am 2026-10-22) and the Armenian Church's English (the Georgian diocese's calendar), so it is kept in parentheses after the standard English. |
| `… and the poor men John and Alexis` | `… and the Voluntary Poor John and Alexis` | `կամաւոր աղքատացն` is the **voluntary** poor. |
| `The Twelve Holy Doctors of Church: …` | `The Twelve Holy Doctors of the Church: …` | `of Church` wanted an article. The Armenian (`վարդապետացն`) has no word for "Church"; it is kept, as `Doctors` alone reads as medical. The name stays the longest served. |
| `… Aristakes, Vrtanes, Housik, …` | unchanged | `Housik` (Յուսիկ), not Wikipedia's `Husik`: the catalog writes `ou` for ու (§0). |
| `Saints Eugenios, Makarios, Valerian, Candidus and Aquila` | unchanged | The Orthodox group of Trebizond is four, without Macarius; the Armenian names all five (`Եւգինէոսի, Մակարիոսի, Վաղերիոսի, Կանդիտոսի եւ Ակիւղասայ`), and the Armenian governs. |

The nine other questions `dev/observance_name_review.py` still listed as open were closed the
same day, their answers already served: the Cornelius rows (one observance, both source
spellings), the two Gregory the Wonderworker lines (their Armenian names different
companions, so two printed lines), `the Other Nicholas`, `the Pit`, `Herbivorous`, the
Second and Sixth Sundays of Lent (§5) and `Fast day` (below). Each row's note says so.

The others first listed here are answered by the names now served: Hakovik, Theodore, the
Holy Martyrs, Vartan and Nicaea through the Companion's wording (§0), the rest by earlier
review. Their rows are `fixed`:

| Component | Served now | Question |
|---|---|---|
| `Saints Jacoc and Themistocles` | `Sts. Hakovik and Themistocles` (§0's transliteration convention) | `Jacoc` is not an English name (`Յակովկայ`, genitive of `Յակովիկ`) |
| `Saint Theodoron the Martyr` | `St. Theodore (Asdvadzadour) the Martyr` | `Աստուածատրոյ` is *Astvatsatur*, usually rendered **Theodore** |
| `Saint Nicholas Wonderworker the Bishop of Myra` | `St. Nicholas the Wonderworker, Bishop of Myra` | the other two components naming him say `the Wonderworker` |
| `Saints Joachim and Anna, … and of Myrophores` | `…, and the Oil-Bearing Women` | the Myrophores are the myrrh-bearing women (`կանանցն իւղաբերից`) |
| `Saints martyrs Antoninus, …` / `Saints virgins Indes and Domna, …` | `Holy Martyrs Antoninus of Alexandria, …` / `Holy Virgins Indes and Domna, …` | lowercase where `Saints Virgins` is capitalised elsewhere |
| `Saints Vardan the General and His Companions - the 1036 Martyrs …` | `Sts. Vartan the General and His Companions, the 1036 Martyrs …` | a hyphen where the source's separator is an em-dash |
| `Commemoration of 318 Fathers of the Holy Council of Nicea (AD 325)` | `Commemoration of the 318 Fathers of the Holy Council of Nicaea (AD 325)` | `Nicea` vs `Nicaea` |

**`… the Seven Herbivorous Hermits` — closed.** `խոտաճարակացն` renders literally
(grass-eating) rather than the more usual `Grass-eating Hermits`; decided, on explicit
request, to keep the literal `Herbivorous`. Independent of that call, this row's
`approved_en` was also missing the source's entire closing clause — see §10 above.

Two of these are larger than a spelling, and blocked on each other.

### `Fast day` — a name, or an attribute? **Answered**

Served on **1,838 days** before §6c, and the parts of that number wanted different answers:

| Origin | Days | Resolution |
|---|---|---|
| generated position label (`_POSITION_FAMILIES` terminal fallthrough) | 1,401 | the **weekly** fast — 703 Wed, 698 Fri. §6c names it specifically |
| the marker is the whole head, or sits beside a *seasonal* day count | 329 | Holy Week (189), the Fast of Prophet Elijah (135), 5 on Dec 9. §6e drops it |
| the marker sits beside a day count on a Wed/Fri inside **no** named fast | 108 | the Assumption octave's 4th/6th day, post-Ascension Eastertide's 46th/48th. §6e drops it |

Two questions. **(a)** Is a fast marker part of what an observance is *called*, or an
attribute of the day? **(b)** If it stays a name, the weekly instances should say which fast
they are rather than sharing one string with the seasonal ones.

**(b) is answered.** §5, §6b and §6d named every week-long fast that had no per-day name
(Illuminator, Nisibis, Prophet Elijah, Varag), so the marker no longer stands in for a
*named* fast anywhere; §6c split the remaining ordinary-time instances by weekday.

**(a) is answered too, and the answer is: an attribute.** §6e stops serving the bare marker
on all 437 days that have another name. The Assumption octave settles it — day 3 (no marker)
and day 6 (marker) have identical readings, as do day 4 (marker) and day 7 (no marker), so
the marker predicts nothing about the propers. Where the fast *is* the observance, the §6c
split names it; everywhere else the day already had a name and the marker only restated it.

This also closes the 108 as a side effect: they no longer share a string with the seasonal
instances, because neither carries one. (3.0.0 took the 108 further, by IR-25: the post-Ascension half
serves the weekly fast beside the day count, the Assumption octave half stays unmarked; see
§6e. The "5 on Dec 9" are Fridays outside the Nisibis fast, where the Conception lifts the
weekly fast.) What was a loose end needing a rewrite of stored
table text turned out not to need the rewrite at all — the component simply is not served.

Nothing replaces it in the payload, and nothing needs to: whether a day is a fast is a
function of the date, which this engine computes. A consumer that wants the fact as a field
can have one later; it would be derived, not recovered, so no data is stranded in the
meantime.

A prediction this section used to carry, now corrected: §6 expected that once the split
landed, the Friday after Ascension would read `… — Friday Fast — Beginning of the Weekly
Fasts`. **It does not.** Easter+40 is inside Eastertide, so the `Nth day of Eastertide`
family claims the position slot long before the fallthrough is reached, and the day still
reads `Forty First day of Eastertide — Beginning of the Weekly Fasts`. The §6 name is
unaffected — `Weekly` is what distinguishes the fast being announced, and no neighbouring
component was ever going to supply it — but the composition never occurs.

## Reviewing

```bash
python dev/observance_name_review.py          # refresh the table (never discards edits)
python dev/observance_name_review.py --check  # report rows the engine does not yet serve
python dev/audit_source_anomalies.py     # hunt for NEW errors in the source
python dev/audit_hy_variants.py          # catalog entries serving a minority Armenian form
```

A day where the source glued several commemorations is reviewed canon by canon, on each
canon's own row. Most glued rows (12) name their halves in `component_ids`. Six merged-day
rows have none, among them the four recomposed by hand in
[section 0](#0-300--clearer-wording-from-the-achrct-companion), so a reviewer finds their
halves through each canon's own row. The atomic view
`dev/observance_name_review_atomic.py` once derived for this was retired with the
sacredtradition.am tooling.

Edit `approved_en` in `dev/observance_name_review.tsv`, say why in `note`, and
`tests/test_observance_name_review.py` will fail until the artifacts are rebuilt (CLAUDE.md
gives the order); the row itself is the registration. That failure is deliberate — it is what stops a reviewed decision from being
lost the next time the artifacts are rebuilt.
