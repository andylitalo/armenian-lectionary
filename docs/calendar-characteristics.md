# Calendar characteristics: what they mean, and what a complete set would hold

**Status: draft, for review by Fr. Mesrop Ash.** The definitions describe what the engine
serves today. The parts marked *open* are liturgical questions still to be decided.

`Calendar` gives facts about the **date**. `Observances` gives marks on each **observance**
of the day. If a fact would change when one of the day's observances is taken away, it
belongs to the observance; if it is a fact of the date, it belongs here.

The facts are independent. None outranks another, and several may be true at once: September
14, 2026 is a feast of the Cross and a day of remembrance of the dead. Which one governs a
service is decided by that service's own rules, not here.

## 1. The keys

| Key | Values | Meaning | How it is decided | Confidence |
|---|---|---|---|---|
| `weekday` | `Monday` … `Sunday` | The civil weekday of the date | arithmetic | certain |
| `is_sunday` | bool | The date is a Sunday | arithmetic | certain |
| `is_dominical` | bool | A Lord's day or feast (տէրունի): every Sunday, Easter's fifty days, the feasts of the Cross and of the Mother of God, and the feasts of the Lord and the Church in `calendar_facts.DOMINICAL_OBSERVANCES` | ids and Easter's date | the days the Ժամագիրք names; **provisional** on weekdays it does not (*open*, §5) |
| `is_fast_day` | bool | The Church calendar keeps the date as a fast day. Not a statement about anyone's practice, nor about how penitential an office is | the fast windows, and the weekly fast where [IR-25](sources/inferred-rules.md#ir-25) marks it | matches every fast the audited Օրացոյցներ print |
| `fast_context` | `null` or one of §2 | The fast the date belongs to | the same | the same |
| `is_saints_day` | bool | At least one observance commemorates saints, the angels or a council of the Fathers | ids | titles corroborated on 1,476 of 1,554 days (§4) |
| `saint_classes` | list, §3 | Broad classes of the saints commemorated. `[]` on a saints' day: no class established | ids | **provisional** (*open*, §5) |
| `is_cross_feast` | bool | A feast of the Holy Cross itself. Not a Sunday counted from it, nor its fast | ids | corroborated on every day (§4) |
| `is_marian_feast` | bool | A feast of the Holy Mother of God, with the nine days of the Assumption and its second Sunday. Not the fast before it | ids | corroborated on every day |
| `is_memorial` | bool | A day of remembrance of the dead (Մեռելոց), and Vardanants, on which the Օրացոյց prints the remembrance too. Not every "Remembrance of …" | ids | corroborated on every day |

`Calendar` is `null` when `Observances` is `[]`, that is, when the day's observances could not
be identified (an install without its catalog). It never happens with the shipped data.

**A Sunday in Great Lent** has `fast_context: "great_lent"` and `is_fast_day: false`. The
context says which season the date is in; the other says whether the date itself is kept as a
fast. The thirteen audited Օրացոյցներ print «Պահք» on no Sunday of Great Lent. The day's
*observance* is still marked `is_fast` in `Observances`, because it names a part of the Lenten
fast. In 1924–2532 those Sundays are the only dates on which `is_fast_day` differs from "some
observance is a fast".

## 2. `fast_context`

| Value | Days |
|---|---|
| `weekly_fast` | A Wednesday or Friday outside every fast below, unless a season or feast lifts it (IR-25); and the Friday after the Ascension, when the fasts begin again |
| `fast_of_catechumens` | Առաջաւորաց: Monday to Friday, ten weeks before Easter |
| `great_lent` | From the Monday seven weeks before Easter to Lazarus Saturday, Sundays included |
| `holy_week` | Palm Sunday to Great Saturday (Palm Sunday is not a fast day) |
| `fast_of_prophet_elijah` | Monday to Friday after Pentecost |
| `fast_of_saint_gregory` | Monday to Friday, the fourth week after Pentecost |
| `fast_of_transfiguration` | Monday to Friday before the Transfiguration |
| `fast_of_assumption` | Monday to Friday before the Assumption |
| `fast_of_holy_cross` | Monday to Friday before the Exaltation of the Cross |
| `fast_of_varaga_cross` | Monday to Friday before the feast of the Cross of Varag |
| `fast_of_advent` | Յիսնակ: the five days after its Barekendan |
| `fast_of_saint_james` | Monday to Friday, the fourth week of Advent |
| `fast_of_nativity` | December 30 to January 4. A Sunday inside it has no context |

## 3. `saint_classes`

| Value | Who |
|---|---|
| `archangel` | Gabriel, Michael and all the heavenly hosts (հրեշտակապետ) |
| `apostle` | The Twelve, the Seventy-Two, the evangelists and other disciples |
| `prophet` | The prophets |
| `forefather` | The Holy Forefathers, Adam to Gideon (նախահարք) |
| `martyr` | Those put to death for the faith |
| `hierarch` | Bishops, patriarchs and catholicoi (հայրապետ) |
| `vartapet` | Teachers of the Church (վարդապետ), the Holy Translators among them |
| `monastic` | Hermits and monks (ճգնաւոր, միայնակեաց) |
| `virgin` | Virgin saints (կոյս) |
| `king` | Abgar, Constantine, Tiridates and Theodosius (թագաւոր), as the Ժամագիրք's litany names them (p. 491). David has his own proper there and is a `prophet` |
| `illuminator` | St. Gregory the Illuminator himself |
| `hripsimian` | St. Hripsime and her companions |

The classes are stated per observance id in `armenian_lectionary/calendar_facts.py`. They were
seeded from the English titles and record what a title says. **They are not yet a review of
each saint**, and some are known to be wrong or missing (§5).

What the classes are for: the choice of texts in the offices. M. Findikyan's *Order of the
Morning Office* (St. Nersess Armenian Seminary, 2010) gives the proclamation after the Morning
Song by class (the Ժամագիրք's own rubrics are in
[`sources/calendar-witnesses.md`](sources/calendar-witnesses.md) §3, and govern where they differ):

| Day | Proclamation |
|---|---|
| Sundays and dominical days | Ասասցուք |
| St. Gregory, Hripsime, apostles, prophets | Աստուած մեծ |
| Patriarchs, vartapets | Առաջնորդք |
| The Nativity, the feasts of the Mother of God, the Presentation of the Lord | Մայր սուրբ |
| Martyrs | Զճգնութիւն |
| Lent and abstinence | Փառաւորեսցուք զամենակալն Աստուած |

The saints' prayer divides the same way in the Ժամագիրք: Որ ընտրեցեր for apostles, prophets,
hierarchs and vartapets (p. 232), Պսակիչ սրբոց for martyrs, hermits and virgins (p. 234). The
outline's "Apostles, Martyrs" for the first is not what the book prints.

## 4. Authorities, and how far they were checked

For these characteristics the published Etchmiadzin Օրացոյց is the definition (Fr. Mesrop
Ash, 2026-12-24). The readings keep their own order of authorities.

1. **The Տօնացոյց (Jerusalem, 1915)** is the manual from which an Օրացոյց is composed: its Second Volume lays out a calendar for each year
   type, set by Easter's date, and its First Volume gives each canon's rubrics
   ([`sources/second_volume_index.md`](sources/second_volume_index.md)). The `Calendar`
   tables have **not** been traced to it line by line.
2. **Inferred rule IR-25** decides where a fast stands or is lifted. Its table gives the
   practice of Etchmiadzin, Antelias, Constantinople and the Companion, which differ.
3. **Thirteen Etchmiadzin Օրացոյցներ** (2013–2020, 2022–2026) are the reference checked:
   [`../reports/oratsouyts_coverage.md`](../reports/oratsouyts_coverage.md),
   [`../reports/oratsouyts_reconciliation.md`](../reports/oratsouyts_reconciliation.md).

The check is one-sided. It fails when an edition states a fact the engine denies; it does not
fail when the engine states a fact the edition does not mention. Over the 4,748 days:

| Fact | Engine says true | The edition says so too | The edition is silent |
|---|---:|---:|---:|
| `is_fast_day` | 1,884 | 1,870 | 14 (Lazarus Saturday 13, February 14, 2013) |
| `is_saints_day` | 1,554 | 1,476 | 78 (councils, Elijah, Jonah, the Beheading of John: wordings the parser does not match) |
| `is_dominical` | 1,661 | 678, all Sundays | **983, every weekday** |
| `is_cross_feast`, `is_marian_feast`, `is_memorial` | all | all | 0 |

The fast windows were set with these same editions in view, so their agreement confirms the
arithmetic; it is not a second, independent authority. Only Etchmiadzin's practice is checked.
One response serves one practice: a variant per See would be a new key or parameter.

## 5. Open questions

- **Which weekdays are dominical?** The Mother See's Ժամագիրք (2016, pp. 5–6) names them
  ([`sources/calendar-witnesses.md`](sources/calendar-witnesses.md) §3), and the table follows it
  (Fr. Mesrop Ash, 2026-12-24): the Last Supper is dominical, and Monday to Friday after
  Pentecost, Elijah's fast, are not. *Still open* are the days it does not name, which the
  engine makes dominical: the weekdays of Eastertide, the Nativity's octave and eve, the
  Saturday after Pentecost, and the days after the Transfiguration.
- **Does `illuminator` extend to St. Gregory's family?** Until decided, the feast of his sons
  and grandsons is a saints' day with no class. The Օրացոյց gives that day the hierarchs'
  entrance hymn, «Զհայրապետականն».
- **Titles that mislead.** Taken from the title's words, not the saint: `apostle` for Phocas
  and Irenaeus ("follower of the Apostles"), for Epiphanius and Babylas and for Severianus
  ("disciples"). Without the class they
  seem to need: the Maccabees, Theodore, Gordius (whose Armenian title says վկայից), Sophia
  and her daughters, George (`martyr`); the councils (`hierarch`); the Discovery of Gregory's relics
  (`illuminator`).
- **Is the class list itself right?** The Ժամագիրք (pp. 359–361) prints propers for archangels,
  prophets, apostles, forefathers, St. Gregory, hierarchs and vartapets as one class, hermits,
  virgins, kings and martyrs. The list here has them all (Fr. Mesrop Ash, 2026-12-24); it
  keeps hierarchs and vartapets apart, and John the Forerunner has no class of his own. The
  Շարակնոց has canons for some of these only (the same document, §4).

## 6. A complete set (draft)

What would be needed to determine every service of a day. "Client" means the service's own
rules decide it from these facts.

| Characteristic | Decides | Today |
|---|---|---|
| Date, weekday, tone | the psalter, the weekday hymns, the tone's canon | `Date`, `weekday`, `Mode` |
| Observances, with stable ids | everything proper to the day | `Observances` |
| Fast day, and which fast | the fasting forms of the offices | `is_fast_day`, `fast_context` |
| Dominical day | Alleluia or «Թագաւոր յաւիտեան»; proclamations; dismissal | `is_dominical` (provisional) |
| Saints' day and class | proclamations, prayers, common hymns | `is_saints_day`, `saint_classes` (provisional) |
| Feast of the Cross | the Cross portion of the Night Office; the evening ending | `is_cross_feast` |
| Feast of the Mother of God | the proclamation Մայր սուրբ | `is_marian_feast` |
| Remembrance of the dead | the memorial office | `is_memorial` |
| Readings, by service | the lections | `ReadingsList`, `Services` |
| Season | seasonal texts | missing: `Season` names an engine tier, and the hosted API leaves it out |
| Rank of the observances | which observance governs a joined day | missing |
| Forefeast, octave and its day, leave-taking | propers that carry over | missing; partly in the names |
| Vigil or forelight (Նախատօնակ, Ճրագալոյց) | which offices are added the evening before | missing |
| The evening's liturgical day | the offices sung on the eve of the next day | missing: a caller asks for the next date |
| Aliturgical day | whether the Divine Liturgy is celebrated | missing; a day with no readings hints at it |
| Blessings and processions (Antasdan, water, grapes) | added rites | missing |
| Proper hymns, proclamations and prayers | the texts | out of scope: the client's rule tables |
