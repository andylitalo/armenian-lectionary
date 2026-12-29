# Which service each reading belongs to: the schema and its evidence

> **Source / provenance:** Տօնացոյց (*Tōnats'oyts'*, 1915), Volume I, pp. 457–551.
> Grabar is quoted from the grabar-ocr **Phase 11** book-wide text
> (`book.bookwide.txt`), taking the majority reading of the three correctors.
> A citation such as **p475.088** means page 475, line 88 of that text. The
> page is the scan page of the 1915 Jerusalem printing (`page_0475`), not always the
> number printed on the page, and other printings paginate differently (#89). The
> English renderings are ours, close to word for word.
>
> **Status:** agreed 2026-12-16 (issue #80, milestone 3.0.0); the shape of the field
> revised 2026-12-21 (`Services`, pointing at the readings by index) and 2026-12-25 (one
> ordered list of items per service). The register is built ([below](#the-register)) and
> served in `Services`.

The Տօնացոյց prints a day's readings in one run of text. Rubrics in that run say
which office or rite each reading belongs to, and sometimes at what hour it is
read. This file records the field that carries those labels, `Services`. For
each decision it cites the print.

## The fields

`ReadingsList` stays one flat list of the day's readings, and `ReadingsRefs` one entry per
`ReadingsList` entry, in the same order. `ReadingsRefs` carries what is true of a
**reading** wherever it is read: its span, `citation`, `kind` and `ranges`. A new field,
`Services`, carries the services: for each, one list, `items`, of what is read in it, in
printed order. An item points into a top-level list by its index, and its `type` says which
list. A client reads them together:

```python
for s in result["Services"]:
    for it in s["items"]:
        if it["type"] == "reading":
            ref = result["ReadingsRefs"][it["index"]]
        elif it["type"] == "non_scripture_reading":
            item = result["NonScriptureReadings"][it["index"]]
        elif it["type"] == "psalm":                  # since 3.1.0
            psalm = result["Psalms"][it["index"]]
        elif it["type"] == "office_gospel":          # since 3.1.0
            gospel = result["OfficeGospels"][it["index"]]
        # any other type: skip it
```

```json
"Services": [
  {"id": "evening", "name": "Evening Office", "hour": 10,
   "items": [
     {"type": "reading", "index": 1, "part": null, "basis": "rubric"},
     {"type": "reading", "index": 0, "part": {"id": "procession", "name": "Procession"},
      "basis": "rubric"}]}
]
```

`items` holds only what the print says is read in that service. What belongs to the day as
a whole is elsewhere: its observances in `Observances`, and later facts about the date in
`Calendar`. One list per service in printed order is what a client showing one tab per
service, with its items labelled in order, needs; the psalms (3.1.0) take their place in
the same list.

| Where | Key | Type | Meaning |
|---|---|---|---|
| `ReadingsRefs[i]` | `kind` | `old_testament` \| `acts` \| `epistle` \| `gospel` | Which kind of book the reading comes from. |
| `ReadingsRefs[i]` | `ranges` | list of `{book, start_chapter, start_verse, end_chapter, end_verse}` | Every range the citation names, in order. The entry's own span is the first. |
| group | `id`, `name` | string, or `null` | The office or rite. `null` only in the last group, which holds the readings no rubric gives a service. |
| group | `hour` | integer or `null` | The hour the book says the service starts. Hours are counted from sunrise, so 9 is about 3 pm. It is `null` when the book prints no hour. |
| group | `items` | list | What the service reads, in printed order. |
| item | `type` | `reading` \| `non_scripture_reading` \| `psalm` \| `office_gospel` | Which list `index` points into: `ReadingsList` and `ReadingsRefs`, `NonScriptureReadings` ([below](#readings-the-print-appoints-that-are-not-scripture)), or, since 3.1.0, the top-level `Psalms` ([README](../../README.md#psalms-the-psalms-sung-in-each-service)) and `OfficeGospels` ([below](#the-sunday-office-gospels)). The values may grow: skip an item whose `type` you do not know. |
| item | `index` | integer | The item's place in that list. |
| item | `part` | `{id, name}` or `null` | A named section inside the service, when the book marks one **and** prints readings in it. |
| item | `basis` | `rubric` \| `office_items` \| `default` \| `reread` \| `inferred`, or `null` | What sets the service ([the register](#the-register)): `rubric` and `reread` are printed rubrics; `office_items` ([IR-13](inferred-rules.md#ir-13)) and `default` ([IR-14](inferred-rules.md#ir-14)) are our reading of the book; `inferred` is a reading an inferred rule moves out of the service its own row gives it ([IR-16](inferred-rules.md#ir-16), below) or gives a service no printed row gives it ([IR-17](inferred-rules.md#ir-17), Palm Sunday's John 12:44-50); on a `psalm` item, a psalm an inferred rule gives the service ([IR-9](inferred-rules.md#ir-9), the Nativity fast's weekday Midday psalm) or names where the print does not ([IR-28](inferred-rules.md#ir-28), the Absolution's «Ողորմեա ինձ աստուած»); on an `office_gospel` item, a Gospel read by an inferred rule ([IR-29](inferred-rules.md#ir-29) to [IR-31](inferred-rules.md#ir-31), the Myrrhbearers'; [IR-33](inferred-rules.md#ir-33), proposed, the Last Gospel). `null` in the last group. |

**One citation, several ranges.** Most citations name one range. A citation names several
where the reading is several pieces: the Song of Songs readings with the Armenian addition
after 8:14, served as chapter 9 («Song of Solomon 8.14, Song of Solomon 9.1-6»), and a
reading whose 1895 base is a list ([`print-alignment.tsv`](print-alignment.tsv)): a cento,
such as Lamentations' «Lamentations 3.22-34, Lamentations 4.20, Lamentations 3.55-56» or
Palm Sunday's two Song readings ([IR-20](inferred-rules.md#ir-20)), and a reading out of
the 1895's order, such as «Malachi 4.5-6, Malachi 4.4». Each is one entry whose `ranges`
hold every piece, and whose own span is the first. A consumer that fetches text reads
`ranges`; one that reads only the span gets the first range. The source's Daniel/Azariah
composite («Daniel 3.1-23, Azariah. 1-68», Jan 5 and Great Saturday) is served as the print
cites it, one range, «Daniel 3.1-90» (p480.060-065, p550.066-067).

Each fact sits where it is true:

- `hour` is a fact about the service on that day, so it is on the group. No day states two
  hours for one service. Should a merge join a stated hour to none, the group takes the
  stated one; none does today (the Annunciation's Midday, which states none, is dropped on
  Great Thursday, [below](#ir-16-on-the-five-days)).
- `basis` and `part` are facts about one place a reading is read, so they are on the
  item. `basis` can differ inside one service (the Annunciation's Liturgy holds
  `reread` readings and `rubric` ones), and a part can recur inside one (the
  Transfiguration's evening).
- `basis` says what sets the **service** only. Where a part begins and ends (the Andastan
  above all, [IR-15](inferred-rules.md#ir-15))
  is our reading of the book either way.

**One group per service.** The groups are in the order the day first reaches each service.
A service the day comes back to would be merged into its first group, its readings in
order; no day in 1924–2532 does that today. Where the Annunciation (Apr 7) falls on a
movable day, the print gives the order:

- The day's own order of offices governs, and the feast's readings join its morning office.
  On Palm Sunday, Great Thursday, Great Friday, Great Saturday and Easter they come before
  the day's Blessing, «եւ ապա սկսեա՛ զաւուր պատշաճն», "and then begin the day's own order"
  (p487.009–017). On Lazarus Saturday and Great Monday to Wednesday the day's Blessing,
  Book and Gospel come first, then the feast (p487.017–028). In the Fifty Days the day's
  Gospel is read after the feast's Book and Gospel (p487.028–031). On the Sunday of the
  World Church, the third Sunday of Eastertide (p489.022), the Andastan's Book and Gospel
  and the Andastan come after the feast's Gospel, then the day's Gospel (p487.031–036).
  `ReadingsList` already lists the readings in this order, so inside a service the
  readings keep it.
- The day's offices before its morning come first: Great Friday's night vigil, «՚ի գիշերին
  հսկումն է» (p477.004), before its morning office (p477.089); Great Thursday's Absolution
  at the third hour (p474.087) before its Midday at the sixth (p475.086).
- A service only the feast has comes after the feast's service before it, or first: the
  night of Palm Sunday, Great Saturday and Easter, which serves no reading of the day's
  own, holds the feast alone (below).

<a id="ir-16-on-the-five-days"></a>**The five days of p487.009–017 ([IR-16](inferred-rules.md#ir-16), an inferred
rule).** On Palm Sunday, Great Thursday, Great Friday, Great Saturday and Easter the feast's
readings are read **once**, at the start of the day's first office, and the feast's Midday,
which on its own day reads the morning's readings again (p487.003–008), is dropped. The print
reads them before the Blessing and then begins the day's own (p487.012–017) and says nothing
of the feast's Midday on these days; both 2023 Օրացոյցs read the seven in Great Friday's
night office (Etchmiadzin at its opening, Antelias after the canon head) and give its
Midday to the Crucifixion alone. The first office
is the night where the print opens the day with one, the morning otherwise:

| Day | First office | Lines |
|---|---|---|
| Palm Sunday | night | «Ի գիշերին հսկումն է» (p471.041–042), its Blessing in the vigil (p471.045–046); the morning at p471.053 |
| Great Thursday | morning | no night office printed: the day opens on its morning (p474.076–077) |
| Great Friday | night | «՚ի գիշերին հսկումն է» (p477.004); the morning at p477.089 |
| Great Saturday | night | «Ի գիշերին» (p479.078), its Blessing in the night («յառաջ քան զՕրհնութիւնն», p479.080–081); the morning at p479.085 |
| Easter | night | «Ի ԳԻՇԵՐԻՆ հսկումն է» (p483.003–004). The register serves the vigil's own readings as the morning (p483.008), so the night holds the feast alone |

Where the first office is the night, the service is not the one the feast's own rows give
its readings (the morning), so they carry `basis: "inferred"`; on Great Thursday they stay
`rubric`, first in the morning. In the night the feast's readings come before any of the
night's own. `ReadingsList` and `ReadingsRefs` do not change.

The rule is applied where the register is paired with the served days
(`dev/print_pass/services.ir16`), so `reading_services.json` states it: on these days the
p487.006 re-read rows are not paired, and on the four days with a night the feast's
readings are `night`, `inferred`. In 1924–2532 it applies on 91 days (Palm Sunday 17, Great
Thursday 24, Great Friday 18, Great Saturday 15, Easter 17) and drops 637 re-read entries;
it moves 469 readings on 67 days (Palm Sunday 119, Great Friday 126, Great Saturday 105,
Easter 119). In 2001–2027 it applies on 2007-04-07, 2012-04-07 (Great Saturday) and
2023-04-07 (Great Friday): 21 dropped, 21 moved.

So 2023-04-07 (Great Friday) runs: the night vigil, the feast's seven readings
(`inferred`) and then the vigil's own; the morning, Great Friday's John 18:28-19:16; the
Crucifixion; the Burial. There is no Midday.

The Annunciation's morning psalm (67:12, p486.071–073) is not served on the four days with a
night: it is placed by the feast's morning readings, which these days read in the night, and
the print says nothing of a psalm there. On Great Thursday, where the feast's readings stay
first in the morning, it is sung before them. This is the maintainer's decision
(2026-12-27), and no inferred rule adds it.

<a id="the-fifty-days"></a>**The Fifty Days (printed, p487.037–038).** When the Annunciation
falls in the Fifty Days, the Sunday of the World Church included, the canon goes on: «Իսկ ՚ի
ճաշուն եւ յերեկոյին՝ սաղմոսք եւ գիրք եւ աւետարանք յարութեան են», "at Midday and in the
evening the psalms, Books and Gospels are the Resurrection's". So the feast's Midday repeat
(the p487.006 re-read rows) is not read on those days; the day's own Midday is. This is the
print, not an inferred rule, and it is kept apart from IR-16 in the code
(`dev/print_pass/services.fifty_days`, `FIFTY_DAYS`). The feast's seven stay in the morning,
before the day's Gospel (p487.028–031). It applies on 267 days in 1924–2532 (1,869 re-read
entries dropped) and 12 in 2001–2027.

The calendars to hand for such a day differ (the maintainer's corpus; line numbers of the
extracted text). Constantinople's Օրացոյց for 2021-04-07 (the
Wednesday of Easter week) follows the print: «Ճաշու գիրք եւ սաղմոս յարութեան են», and its
Liturgy has only Acts 3:22-4:12, James 1:1-12 and Luke 24:36-40
(Կոստանդնուպոլիս 2021, l. 1142–1143). Antelias's for the same day
dissents: under «Ճշ. ընթ.» it lists the day's three and then «Գիրք եւ Աւետարան աւետման», the
feast's seven (Անթիլիաս 2021, l. 2440–2445). The print governs.

**A repeat is an index appearing again.** There is no repeat flag: "already seen" is
computable, and `basis` says `reread` where a rubric reads a service's readings again. An
index can come back in another group or in the same one (Palm Sunday's evening reads John
12:12-23 at the door, p472.029, and after the Andastan, p473.072). Where the source serves
one citation twice (Great Friday's Jeremiah 11:18-12:8 and Isaiah 52:13-53:12, once in the
Crucifixion and once in the Burial), those are two readings with two indexes. A citation is
therefore not an identity key within a day; the index is.

**Every reading is in `Services`.** The readings no rule covers go in one last group whose
`id`, `name` and `hour` are `null` ([below](#the-register)). In 1924–2532 no reading is left
there today; the group stays in the schema for the readings a later change may serve before
a rule covers them. Since 3.1.0 no day has `"Services": []`: every day has the Rest office's
group (`rest`, [below](#the-rest-hours-gospel-and-the-last-gospel)), and a day with no
readings has only that group. Read an empty `Services` as nothing known, never as no
services (see [Forward compatibility](#forward-compatibility)). An install without `reading_services.json`
serves every reading in that last group: the same shape with nothing known.

**What varies with `language`.** The group and part `name`s, and, outside `Services`,
`ReadingsList`, `Liturgical Day`, `Observances[].name`, `NonScriptureReadings[].name` and
`ReadingsRefs[].alignment` (the KJV's numbering under `en`, Nor Ejmiatsin's under `hy`;
decided 2026-12-21). The ids, the item `type`, `index`, `hour`, `basis`, `source` and every other key of `ReadingsRefs` (`book`, the spans,
`citation`, `printed`, `kind`, `ranges`, `mid_verse`) are the same in both languages. The
ids come from a shipped catalog. They never change.

**`basis` is a string whose values may grow.** It says what sets the **service** of that
place, nothing else. A client that switches over its values keeps a default branch. Two
sibling keys on an item are reserved: `rule`, to name the inferred rule a basis rests on
(`office_items` is IR-13, `default` IR-14, `inferred` IR-16, IR-17 or IR-26, and on an
`office_gospel` item IR-29 to IR-31 and IR-33; the register's `note` names
it on each row), and `lines`, the print lines that set
it. Both come with #81 and its approved follow-up.

### Forward compatibility

3.x only adds. A client written against 3.0.0 keeps working if it follows these:

- **`ReadingsList`, `ReadingsRefs` and the items of type `reading` hold only lectionary
  readings**, each of one `ReadingsRefs[].kind`. Today's kinds are `old_testament`, `acts`,
  `epistle` and `gospel`; `ReadingsRefs[].kind` may grow (below), so skip a
  `ReadingsRefs[].kind` you do not know. A psalm, a Մեսեդի, an
  Alleluia verse, a canticle or prayer from scripture, or a hymn is never an entry, even
  when it is said whole or cited by chapter and verse: the Prayer of Jonah in the Great
  Thursday penitents' order (Jonah 2.3-10 in the print's numbers, p475.026–028) and the
  Magnificat («Մեծացուսցէ», Luke 1.46-55), one of the evening Մեսեդի (p458.053–054,
  p528.002), are not entries. Every item of type `reading` has an `index` into
  `ReadingsRefs`, so the client loop above stays right in every 3.x.
- **New types of item come as new `type` values in `Services[].items`**: psalms, canticles, hymns,
  prayers, rubrics, each in its printed place, with its content in a **new top-level list**
  the item's `index` points into, never inside `ReadingsList` or `ReadingsRefs`. **Skip a
  `Services` item whose `type` you do not know.** The first is `non_scripture_reading`, into
  `NonScriptureReadings` ([below](#readings-the-print-appoints-that-are-not-scripture)), the
  second, since 3.1.0, `psalm`, into the top-level `Psalms`, which holds the psalmody
  whatever its book, a canticle from Luke included, and the third `office_gospel`, into
  `OfficeGospels` ([below](#the-sunday-office-gospels)). An entry of a new list may have no
  Bible reference (a refrain, a hymn text that is not scripture). No response uses a
  reserved name today (`tests/test_reading_services.py`,
  `test_the_reserved_names_are_served_nowhere`).
- **Facts about the date come in `Calendar`** (top level, reserved): whether the day is a
  fast day and which fast, and more later, as an object with snake_case keys (`null` when
  the day's observances are not identified). A fact about one observance comes as a new
  key in its `Observances` entry, never in `Calendar`.
- **A group may have no item of type `reading`, and new groups may appear** on a day, in the day's order,
  between the ones served today (a morning office with only psalms and hymns; a day with no
  readings may then have groups). Some do today: the Sons of Thunder's morning, which reads
  only a reading that is not scripture
  ([below](#readings-the-print-appoints-that-are-not-scripture)), a Sunday morning that
  reads only its office Gospels, and the Rest office's `rest` group, which every day has,
  with its one Gospel ([below](#the-rest-hours-gospel-and-the-last-gospel)). Find a group by its `id`, never by its position, and do
  not read an empty `Services` as "no services".
- **Ids and enum values only grow**: service and part ids, `Services[].items[].type`,
  `ReadingsRefs[].kind`, `basis`, and
  `ReadingsRefs`' `mid_verse`, `alignment[].numbering` and `alignment[].fit`. Treat an
  unknown id as a named service you have no mapping for, and an unknown value as unknown.
- **Skip keys you do not know**, at every level.
- **`Version`** (top level) is the package version that served the response, in semver.

**An id translates the book's own word.** Each `service` or `part` id is the
English for the term the Տօնացոյց prints. It is not a term borrowed from another
tradition or from a client. A client that groups readings differently, such as
Catena's `vespers / matins / liturgy`, maps our ids to its own in a separate
table ([below](#mapping-to-clients)). The API stays in the book's terms, and
each client's choices stay in its own mapping.

### Readings the print appoints that are not scripture

The print appoints seven readings that are not scripture (issue #135). They have no Bible
reference, so under the rules above they are never entries of `ReadingsList` or
`ReadingsRefs`. They come by reference only, in a top-level list of their own,
`NonScriptureReadings`, and as items of type `non_scripture_reading` in their service's `items`:
the engine never serves their text. sacredtradition.am lacks all seven, and no
release before this one served them. Each falls on 609 days in 1924–2532 and 27 in
2001–2027, once a year.

```json
"Services": [
  {"id": "midday", "name": "Midday Office", "hour": null,
   "items": [
     {"type": "reading", "index": 0, "part": null, "basis": "rubric"},
     {"type": "non_scripture_reading", "index": 0, "part": null, "basis": "rubric"},
     {"type": "reading", "index": 1, "part": null, "basis": "rubric"},
     {"type": "reading", "index": 2, "part": null, "basis": "rubric"}]}
],
"NonScriptureReadings": [
  {"id": "death_of_zechariah", "name": "Death of the Prophet Zechariah",
   "source": {"work": "haysmavurk", "date": "05-15"}}
]
```

| Where | Key | Type | Meaning |
|---|---|---|---|
| top level | `NonScriptureReadings` | list | The day's readings that are not scripture, in the order they are placed; `[]` on most days. |
| entry | `id` | string | From the catalog below. Ids never change. |
| entry | `name` | string | In `language`. The Armenian is the print's own words; the English translates them. |
| entry | `source` | `{work, date}` | Where the text is: `work` is `haysmavurk` (the Յայսմաւուրք) or `chashots` (the Ճաշոց); `date` is the Յայսմաւուրք's day, `MM-DD`, and `null` for the Ճաշոց. `work` may grow. The print names the work only for c–f (below); for a, b and g, `chashots` says the Ճաշոց prints the text at that point (for a, an identification by position only). |
| item | `type` | `"non_scripture_reading"` | In its service's `items`, at the place the print reads it. |
| item | `index` | integer | The entry's place in `NonScriptureReadings`. |
| item | `part`, `basis` | as on a reading | The part of the service, and what sets the service (`rubric`, or `office_items` by [IR-13](inferred-rules.md#ir-13)). |

**The place in `items` is the printed place.** The engine puts each one right after the
first item of the reading it follows, by that reading's printed citation (the catalog's
`after`), or first in the group. The order of `items` holds for every type, so a later type
takes its place among them: on Easter+28 the print gives Psalm 96, then the Letter of St.
Cyril of Jerusalem, then Galatians 6.14 (p492.039–042). Today the Letter is the group's first
item; when psalms are served, Psalm 96 is an item of type `psalm` before it. The Sons of
Thunder is the same case (the psalm «Դա՛րձ անձն իմ», then the reading, p548.078–086).

**The Sons of Thunder's morning is a group with no scripture reading.** That day prints no
morning scripture reading, so its `Services` is `morning`, whose `items` hold only the
repose of St. John, then `midday`. It is the only group in 1924–2532 with no item of type
`reading`: find a group by its `id`, as the rules above ask, and do not assume a group has
one.

The seven add to the scripture readings and change none of them: taking out
`NonScriptureReadings`, the items of type `non_scripture_reading`, and the Sons of Thunder's
morning group, leaves every response of 1924–2532, in both languages, what it would be
without them (`tests/test_non_scripture_readings.py` checks it on every kind of day).

| | id | Lines | Day | Service, part; place in `items` | `name` (en / hy) | `source` |
|---|---|---|---|---|---|---|
| a | `testament_of_great_friday` | p478.028–030 | Great Friday | morning, after John 18.28–19.16, the only reading there (item 1) | Testament of Great Friday / Կտակ մեծի ուրբաթու | `chashots` |
| b | `letter_of_cyril_to_constantius` | p492.040–041 | Easter+28, the Appearance of the Holy Cross | morning, `blessing_of_the_fields`; before Galatians 6.14–18, first in the group (item 0) | Letter of St. Cyril of Jerusalem / Թուղթ Կիւրղի | `chashots` |
| c | `death_of_zechariah` | p512.020–022 | Easter+86, St. Zechariah the Prophet | Midday, after Zechariah 3.7–4.9 (item 1) | Death of the Prophet Zechariah / Մահ Զաքարեայ | `haysmavurk`, `05-15` |
| d | `hosea_oak_of_shiloh` | p512.064–065 | Easter+90, the Twelve Apostles | Midday, after Exodus 15.23–27 (item 2) | From Hosea / Մարգարէ Ովսէ | `chashots` |
| e | `jeremiah_hides_the_ark` | p513.047–049 | Easter+97, the Old Ark | Midday, after 2 Samuel 6.12–19 (item 4) | From Jeremiah / Մարգարէ Երեմիա | `chashots` |
| f | `death_of_isaiah` | p516.087–089 | Easter+102, St. Isaiah the Prophet | Midday, after Isaiah 6.1–10 (item 1) | Death of the Prophet Isaiah / Մահ Եսայեայ մարգարէի | `haysmavurk`, `07-06` |
| g | `repose_of_john_the_evangelist` | p548.084–086 | the Sons of Thunder, James and John | morning (`basis: "office_items"`, IR-13), a group of its own (item 0) | Repose of St. John the Evangelist / Էր ընդ եղբարսն երանելին | `chashots` |

The evidence, reading by reading. Ճաշոց places are line ids of the Jerusalem 1967 Ճաշոց's
machine draft ("Ճաշոց PDF"); its text is not quoted here.

- **a.** «Եւ ապա ընթեռնուցուն զԿտակն մեծի ուրբաթու՝ որ յաղագս խաչելութեանն Քրիստոսի»,
  "and then let them read the Testament of Great Friday, on the Crucifixion of Christ",
  after the morning office's Gospel and the Veneration of the Cross, with its Քարոզ and
  prayer (p478.020–028), and before the third hour (p478.033); uncited. At the same point,
  after «Խաչն կենարար» and before the third hour, the Ճաշոց prints a homily of Jacob of
  Serug (Ճաշոց PDF p235.040–p240.014). That the «Կտակ» is this homily is **an
  identification by position**, an inference; that it is not scripture is well supported.
  Its `source` is the Ճաշոց on that identification.
- **b.** «Թուղթ Կիւրղի, Թագաւորի աստուածասիրի», the title and first words, after Psalm 96
  and before Galatians 6.14–18. The Ճաշոց's heading (Ճաշոց PDF p380.035–036) names it the
  letter of Cyril of Jerusalem to the Emperor Constantius on the cross seen in the sky, and
  prints it at the same point (to p382.049). That it is read aloud, and that it falls in
  the Andastan ([IR-15](inferred-rules.md#ir-15): the readings after the last psalm before
  the signing of the fields, p492.046), are inferences.
- **c.** «Մահ Զաքարեայ. այս ոչ գոյ ՚ի յԱստուածաշունչն, այլ Յայսմաւուրքէն է եդեալ. տե՛ս ՚ի
  մայիսի 15», "the Death of Zechariah: this is not in the Bible, but is taken from the
  Յայսմաւուրք; see May 15". The Ճաշոց has it at the same place (Ճաշոց PDF p551.020–045).
- **d.** «Մարգարէ Ովսէ. Եւ եկեսցէ տէր. Ոչ գոյ ՚ի յԱստուածաշունչն, տե՛ս ՚ի Ճաշոցն», a
  reading "from Hosea" which the print says is not in the Bible, "see the Ճաշոց". The
  Ճաշոց prints it at the same place (Ճաշոց PDF p555.085–p556.003; the machine draft drops
  a line of it, read from the page image). Its subject, the Lord's coming to earth and the
  oak at Shiloh divided into twelve, is the sign the Lives of the Prophets gives under
  Hosea. `name` keeps the print's label; the identification is recorded here only.
- **e.** «Մարգարէ Երեմ. Մարգարէն երեմիա. վ. մինչեւ ցայսօր. Այս ոչ գոյ ՚ի
  յԱստուածաշունչն, տես ՚ի Ճաշոցն», "from Jeremiah", likewise not in the Bible. The Ճաշոց
  prints it at the same place (Ճաշոց PDF p565.074–p566.005). Its subject, Jeremiah hiding
  the ark in a rock before the Temple fell and sealing it with God's name, unread to this
  day, is the Lives of the Prophets' under Jeremiah; 2 Maccabees 2.4–8 tells the hiding
  otherwise. `name` keeps the print's label, its abbreviation «Երեմ.» written out as the
  reading's first words spell the name; the identification is recorded here only.
- **f.** «Մահ Եսայեայ մարգարէի. Ոչգոյ ՚ի յԱստուածաշունչն, այլ ՚ի Յայսմաւուրքէն է եդեալ,
  տես ՚ի յուլիսի 6», "from the Յայսմաւուրք, see July 6" (the print's p516.086 holds only
  the Isaiah citation). The Ճաշոց has it at the same place (Ճաշոց PDF p586.049–067).
- **g.** «Եւ ապա սկսանիցին ընթեռնուլ. Էր ընդ եղբարսն երանելին», "and then let them begin
  to read: The blessed one was with the brethren", after the morning psalm «Դա՛րձ անձն իմ»
  (p548.078–084) and before the Արարչական. The print gives no title, only the first words:
  the Armenian `name` is those words, and the English one ("Repose of St. John the
  Evangelist") says what the reading is, as the Ճաշոց heads it (Ճաշոց PDF
  p796.001–p798.069). The day's morning has items («ահ.», «Մեծ.»,
  «Մկք.», p548.075–077) and no service word, so its service is the morning by
  [IR-13](inferred-rules.md#ir-13).

The catalog is [`non-scripture-readings.tsv`](non-scripture-readings.tsv): one row per
reading, with the observance ids that pick out its day, its service, part, basis and the
printed citation it follows, and, not served, its Տօնացոյց lines, the rubric that sets the
service, its Ճաշոց lines, a `kind` (`homily`, `letter`, `life`, `prophecy`) and the
evidence. `python -m dev.print_pass.non_scripture` projects it to
`armenian_lectionary/data/non_scripture_readings.json` (`--check` exits 1 if stale).

### The Sunday office Gospels

The Sunday morning office reads two Gospels that are not the day's lectionary readings
(#85, #128). The Ժամագիրք (the Book of Hours, Jerusalem, 1915; scans 179–452 of the same
PDF) prints them. The Տօնացոյց mostly does not cite them:

- **the Myrrhbearers' Gospel** («Իւղաբերից աւետարան», p278.001–283.013): the burial and
  resurrection of the four Evangelists, read after the office's «Հարց». That one is read
  every Sunday, and which one, is inferred rule [IR-29](inferred-rules.md#ir-29).
- **the Healing Gospel** («աւետարան բժշկութեան»): «Յաւուրս կիւրակէից աստ ընթերցեալ լինի
  աւետարան բժշկութեան», read after Psalm 112 (p303.052–053, p304.010–012). It is one of
  four (p304.013–306.013).

They are never entries of `ReadingsList` or `ReadingsRefs`. They come in a top-level list
of their own, `OfficeGospels`, and as items of type `office_gospel` in the `morning`
group:

```json
"Services": [
  {"id": "morning", "name": "Morning Office", "hour": null,
   "items": [
     {"type": "office_gospel", "index": 0, "part": null, "basis": "inferred"},
     {"type": "office_gospel", "index": 1, "part": null, "basis": "rubric"}]},
  {"id": "midday", …}
],
"OfficeGospels": [
  {"book": "Luke", "start_chapter": 23, "start_verse": 50, "end_chapter": 24,
   "end_verse": 12, "citation": "Luke 23.50-24.12", "printed": "Luke 23.50-24.12",
   "kind": "myrrhbearers", "ranges": […], "mid_verse": [],
   "alignment": [{"usfm": "LUK", …, "numbering": "kjv", "fit": "exact"}],
   "id": "myrrhbearers_luke", "extent": "whole", "source": "zhamagirk",
   "text_lines": ["p280.056-281.053"]},
  {…, "citation": "Luke 9.37-44", "kind": "healing", "mid_verse": ["end"],
   "alignment": [{"usfm": "LUK", "start_chapter": 9, "start_verse": 37, "end_chapter": 9,
                  "end_verse": 43, …}], "id": "healing_luke", "extent": "whole",
   "source": "zhamagirk", "text_lines": ["p305.012-043"]}
]
```

An entry has `ReadingsRefs`' keys and meanings: the 1895's numbering, `printed`, `ranges`,
`mid_verse`, and `alignment` in the language's Bible. Its `kind` is `myrrhbearers` or
`healing`, not a `ReadingsRefs` kind. Then come:
- `id`: one of 15, never changing;
- `extent`: `whole`, `burial` or `resurrection`;
- `source`: the book the passage is printed in. That is `zhamagirk` for all but the Bun
  Barekendan's Matthew 27.57–61, which only the Տօնացոյց prints (p466.045–046), so its
  `source` is `tonatsooyts`;
- `text_lines`: where the 1915 PDF prints the passage, by line id. The Ժամագիրք's ids are
  those of the research OCR (`grabar-ocr/runs/zhamagirk_survey/root`) and may move by a
  line or two when its layout is reviewed.

**Which one.** One of each a Sunday, by the tone: `Mode.Number % 4` gives 1 John, 2 Luke,
3 Mark, 0 Matthew. The Ժամագիրք prints the tone pairs beside each Healing Gospel: Matthew
ԲԿ ԴԿ, Mark ԲՁ ԴՁ, Luke ԱԿ ԳԿ, John ԱՁ ԳՁ. For the Myrrhbearers' Gospel the same key is
inferred rule [IR-29](inferred-rules.md#ir-29) (`basis: "inferred"`).

**The Myrrhbearers' Gospel's three forms.**
- **Lent**, from the Bun Barekendan (Easter−49) through Palm Sunday: the burial part only
  (printed, p466.047–048, p471.047–049). That is Matthew 27.57–61, Mark 15.42–16.1, Luke
  23.50–56 and John 19.38–42.
  - Mark's, Luke's and John's burial parts are the Ժամագիրք's first paragraphs. Each ends on
    a centred, paragraph-final line (p280.027, p281.014, p282.012), and the resurrection
    opens with a large initial.
  - The Տօնացոյց divides Mark the same way (p483.043–045, p483.029–031). The 2016
    Etchmiadzin Ժամագիրք's 15.42–47 | 16.1–8 departs from both 1915 books.
  - The Ժամագիրք prints no Matthew burial; Matthew's is [IR-30](inferred-rules.md#ir-30).
- **From Easter through Pentecost:** the resurrection part, «երեք գլխոց յետին փոխն», "the
  last section of three", and Matthew's in full, «զՄատթէոսինն՝ լման» (p483.013–015). That
  is Matthew 28.1–20, Mark 16.2–8, Luke 24.1–12 and John 20.1–18. Pentecost is
  [IR-31](inferred-rules.md#ir-31).
- **Every other Sunday:** the whole. That is Matthew 28.1–20, Mark 15.42–16.8, Luke
  23.50–24.12 and John 19.38–20.18.

**Where it is a reading already.** Easter's canon cites John 20.1–18 (p483.010–012), and the
Bun Barekendan's cites Matthew 27.57–61 (p466.045–046). There they are the day's readings,
so those 1,218 Sundays in 1924–2532 (54 in 2001–2027) have no `office_gospel`.

A Sunday with its own proper still reads it, as on 2027-01-10, the Theophany octave's fifth
day. The canons of Theophany, the Presentation and January 5 say so: «Իսկ թէ ՚ի կիւրակէի
հանդիպի, Իւղաբերից աւետարանն կարդասցեն» (p457.028–029, p463.045–047, p550.019–021).

**Where the Healing Gospel gives way.**
- **Printed:** on the dominical feasts the index's psalms, readings and Gospels are read
  instead, «Եւ ի տօնս տէրունականս սաղմոսք և գիրք և աւետարանք ըստ ցուցակին» (p304.011–012).
- **Inferred, [IR-32](inferred-rules.md#ir-32):**
  - It also gives way wherever the Տօնացոյց prints a morning Gospel for the day (#128).
  - It gives way on the feasts of the Cross, which the night rubric names beside the
    dominical feasts (p216.010), but not on the Church's.
- **The dominical feasts** are the Ժամագիրք's own list (p232.064–070):
  - Theophany;
  - «Գալստեան», read as Palm Sunday (the reasons are below);
  - «Տնօրէնութեան» and the Betrayal (Great Thursday);
  - the Crucifixion and Burial (Great Friday);
  - the Resurrection, the Ascension, Pentecost and the Transfiguration.
- **Why «Գալստեան» is Palm Sunday.** The list names the Մաղթանք's forms. The Տօնացոյց sets
  the Մաղթանք in its «գալստեանն» form for Palm Sunday's week (p473.091–092), under the
  canon «Կանոն Գալստեան Քրիստոսի» (p471.039). The Presentation is «Տեառնընդառաջ»
  (p466.078), or the «Քառասնօրեայ» Coming, qualified (p462.050).
- **The Cross feasts** are the four the night rubric names (p216.010).
- **The lists change no served day.** Every one of those Sundays has a morning Gospel of the
  Տօնացոյց's, and so has every Sunday Presentation (`tests/test_office_gospels.py`).
- **The yield.** IR-32 alone withholds the Healing Gospel on 11,356 Sundays in 1924–2532:
  Lent 3,654, the Fifty Days 3,045, others 4,657. In 2001–2027 it is 502.
- **`basis`.** The Healing item keeps `basis: "rubric"`: it is served only where the printed
  rubric reads it and nothing takes its slot.

**Where it is placed.**
- **The Myrrhbearers' Gospel** is the morning's first item. The office reads it after the
  «Հարց», before the morning's readings, psalms and other items (Palm Sunday,
  p471.046–053; Easter, p483.009–016, where it comes before «Տէր յերկնից»; the
  Presentation, p463.044–051).
- **January 5 and 6:** the print reads it after the day's first morning Gospel. On January
  5 that is Luke 1.26–38 (p550.015–021). On January 6 it is Luke 2.15–20 and the morning
  song with its refrain «Ի վայելչութիւն սրբոց» (p457.022–029). That refrain is the
  song's, not the psalm served as an item: Ps 109.3 «Սաղմոս ՃԹ. կցորդ՝ Ի վայելչութիւն»
  comes later, before Matthew 1.1–17 (p457.045–046), so the Myrrhbearers' item is well
  ahead of it.
- **January 13** prints no Sunday rubric, but its morning runs in January 6's order: Luke
  2.8–14, the Gloria split, Luke 2.15–20, the morning song (p459.046–058). So it follows
  January 6. Here Ps 109.3 follows the morning song directly (p459.058–059), so the
  Myrrhbearers' item, after the song, comes before the psalm's item.
- **The Healing Gospel** is the morning's last item, in Psalm 112's place. Psalm 112 itself
  is not served on an ordinary Sunday (the psalms are served where the Տօնացոյց cues
  them), so the two items are in the office's order with nothing between them.
- A Sunday with only a `midday` group gets a `morning` group before it.

**Counts, 1924–2532 (2001–2027 in brackets).**
- 31,776 Sundays: 15,459 read both Gospels (686), 15,099 the Myrrhbearers' only (668),
  and 1,218 neither (54).
- Myrrhbearers', by Evangelist: John 6,924 (306), Luke 7,961 (353), Mark 8,141 (361),
  Matthew 7,532 (334).
- Myrrhbearers', by form: whole 22,641 (1,003), burial 3,654 (162), resurrection 4,263
  (189).
- Healing: John 3,809 (169), Luke 4,168 (186), Mark 3,739 (163), Matthew 3,743 (168).

**Where the Companion differs.**
- **Spans.** It reads Matthew's Myrrhbearers' Gospel as 27.57–28.20 and the Luke Healing
  Gospel as 9.38–44, and serves no John Healing Gospel. The spans served are the 1915
  books':
  - Matthew 28.1–20: the Ժամագիրք's Matthew is headed «Վասն յարութեան», the resurrection
    only (p278.046–047).
  - Luke 9.37–44, to «մեծամեծացն աստուծոյ»: that is the KJV's 9.37–43a, and the Տօնացոյց
    prints the same span (p542.039–041).
  - John 4.46–54 (p305.044–306.013).
- **Days.** It shows these Gospels only for 2026-12-13 to 2027-01-31.
  - It gives the same Evangelist as IR-29 on all 7 Sundays where it serves a Myrrhbearers'
    Gospel.
  - It serves none on 2027-01-10.
  - On 2027-01-17 it serves Matthew's Healing Gospel, where the Տօնացոյց prints a morning
    Gospel (Luke 4.14–30).

**Not built yet.** The night office's Rest and Crucifixion Gospels (p213–224), read by the
tone, come later, as new `kind` values of the same list.

### The Rest hour's Gospel and the Last Gospel

Two more Gospels are read whatever the weekday and the tone, one in the day's last office and
one at the end of the Liturgy. They are entries of `OfficeGospels` and items of type
`office_gospel`, like the Sunday ones:

```json
"Services": [
  …,
  {"id": "midday", "name": "Midday Office", "hour": null,
   "items": [
     {"type": "reading", "index": 0, …}, {"type": "reading", "index": 1, …},
     {"type": "reading", "index": 2, …},
     {"type": "office_gospel", "index": 2, "part": null, "basis": "inferred"}]},
  {"id": "rest", "name": "Rest Office", "hour": null,
   "items": [{"type": "office_gospel", "index": 3, "part": null, "basis": "rubric"}]}
],
"OfficeGospels": [
  …,
  {"book": "John", "start_chapter": 1, "start_verse": 1, "end_chapter": 1, "end_verse": 14,
   "citation": "John 1.1-14", "kind": "last_gospel", …, "id": "last_gospel_john",
   "extent": "whole", "source": "pataragamatoyts",
   "text_lines": ["B1960:p52-53", "L1908:p109-110"]},
  {"book": "John", "start_chapter": 12, "start_verse": 24, "end_chapter": 12,
   "end_verse": 26, "citation": "John 12.24-26", "kind": "rest_hour", …,
   "id": "rest_hour_john", "extent": "whole", "source": "zhamagirk",
   "text_lines": ["p443.015-041"]}
]
```

`OfficeGospels` is in the order of the day: the Sunday morning's, then the Last Gospel, then
the Rest hour's.

**The Rest hour's Gospel**, John 12.24–26 (`kind` `rest_hour`).
- The Ժամագիրք prints it in the Rest office, «ՀԱՆԳՍՏԵԱՆ ԺԱՄՈՒՆ» (p437.001), the day's last
  hour, after the evening and the Peace office («ԽԱՂԱՂԱԿԱՆ ԺԱՄՈՒՆ», p414.003–004).
  «Ալէլուիա. Օրթի», the deacon's call, «… որ ըստ Յովհաննու» and the text: p443.015–041.
- The print gives no chapter. The citation is identified from the words: they are the 1895
  Bible's John 12.24–26 word for word, the span the Տօնացոյց cites four times (p458.076–077,
  p499.015–016, p509.029–030, p548.056–057).
- It is the one item of the `rest` group («Հանգստեան ժամ», Rest Office), the day's last
  group, which the catalog adds for it. `basis: "rubric"`: the print sets the service by
  printing the Gospel inside the office's fixed order.
- It is read **every day**. No rubric of either 1915 book drops the Rest office (open
  questions below).
- It is not the night office's «հանգստեան աւետարան» (p204.041), the tone's Gospel of the
  repose, which is another passage, not built yet. That is why the `kind` is `rest_hour`.

**The Last Gospel**, John 1.1–14 (`kind` `last_gospel`).
- It ends the Divine Liturgy. Neither 1915 book prints it: the Liturgy book
  (Պատարագամատոյց) does, so its `source` is `pataragamatoyts`.
- Its `text_lines` cite the editions by a prefix and a page, the place and the year, as the
  #81 design writes a source other than the 1915 PDF (`J1915:`, `E2027:`), never by line:
  - `B1960:p52-53`, Missakian (Boston, 1960; cited only): the rubric «… որ ըստ Յովհաննու
    (Յվ. Ա.–1–14)», "the first fourteen verses", p. 52, and the text, p. 53;
  - `L1908:p109-110`, the London translation (1908): 1.1–14, to "full of grace and truth",
    under a rubric misprinted «Chap. v., 1-18».
  Catergian (Vienna, 1897, `V1897` p. 719) gives only the first words, and is kept in the
  register's note.
- It is the **last item of the day's Liturgy group**: `midday`, or `lamplighting` on January
  5 and Great Saturday, whichever first reads a Gospel. Which days have a Liturgy is inferred
  rule [IR-33](inferred-rules.md#ir-33), **proposed**, so the item is `basis: "inferred"`.
- **Not in the Fifty Days** (Easter to Pentecost, offsets 0 to +49). Catergian reads another
  Gospel then, «Իսկ ի Յինանսն. Եւ իբրեւ ճաշեցին, եւն», John 21.15 by its first words, to no
  stated end. It is withheld rather than guessed.
- On January 6 it comes before the blessing of the water, which follows the Liturgy
  («զկնի պատարագին», p458.001); on January 5 and Great Saturday before the pre-feast office
  (p550.084–085, p480.084).

**Counts, 1924–2532 (2001–2027 in brackets).** 222,434 days (9,861).
- The Rest hour's Gospel: every day, 222,434 (9,861).
- The Last Gospel: 168,658 days (7,479): `midday` 167,440 (7,425), `lamplighting` 1,218
  (54). Withheld in the Fifty Days on 30,450 Liturgy days (1,350).
- No Liturgy: 18,601 days with a Midday that reads no Gospel (824), 4,725 with no Midday
  (208).

**Open questions** (each served as stated until the maintainer decides):
1. **Days without the Rest office.** No rubric drops it, so it is served every day. These
   rubrics name the evening's end without it, and may mean the hour is not said:
   - the Lenten weekdays' evening, «Իսկ յերեկոյսն զԽաղաղականն, … եւ ապա Հոգւոց. եւ
     արձակին … մինչեւ ՚ի Ծաղկազարդն» (p467.023–027): the Peace office, the requiem, the
     dismissal; about 30 days a year, 18,270 in 1924–2532;
   - the Catechumens' fast, «եւ Խաղաղական՝ որպէս ՚ի հասարակ աւուրս պահոց» (p463.083–085),
     5 days a year;
   - Great Thursday's Washing of the Feet (p476.040), before Great Friday's night vigil
     (p477.004); Great Friday's Burial (p479.031); the Lamplighting and pre-feast office of
     Great Saturday and January 5 (p480.084, p550.084); 609 days each;
   - the evening Dismissal from Easter (p484.078), with its own psalm, Gospel and prayer,
     «Թագաւոր խաղաղութեան»; if it takes the Rest office's place on each of the Fifty Days,
     30,450 days;
   - «Եւ ապա Խաղաղական՝ անխափան» (p507.017).
2. **The Last Gospel in the Fifty Days**: withhold (served now), serve John 21.15 to an end
   the maintainer settles, or serve 1.1–14. And whether Great Saturday's Lamplighting,
   Easter's eve (offset −1), counts with them: served now.
3. **Which days have a Liturgy** ([IR-33](inferred-rules.md#ir-33)): 5,996 days read an
   Apostle at Midday but no Gospel, and have none.

The register is [`office-gospels.tsv`](office-gospels.tsv). It has one row per Gospel, with
its tones, citation, alignment, source, lines, the Տօնացոյց lines that print the same span,
the days it is read and the evidence. `python -m dev.print_pass.office_gospels` projects it
to `armenian_lectionary/data/office_gospels.json`; `--check` exits 1 if the JSON is stale,
and `--sweep FIRST LAST` prints the counts.

## Why `hour` is a separate field

### Ճաշու is the third, sixth and ninth hours said together, and its readings are read once

The Ճաշու office joins the three day hours. Each hour has its own Ողորմեա
("Have mercy"). The book has the three said together, and then the day's Book
read **once**, after all three:

> p466.088 «՚ի Ճաշուն զերեք Ողորմեայսն միայն ասա … զկնի՝ Գիրք և Հոգւոց»
> "At Midday say only the three Ողորմեա … then the Book and the requiem."

> p463.004 «զերիս Ողորմեայսն ըստ կարգի աւուրն ասասցեն. եւ զաւուր Գիրքն ընթեռնուցուն»
> "They say the three Ողորմեա in the day's order, and read the day's Book."

> p463.081 «Ի Ճաշու զերեք Ողորմեայսն միայն ասա, ապա Հոգւոց, եւ ոչ զայլ ինչ, զի ընթերցմունք ոչ գոն»
> "At Midday say only the three Ողորմեա, then the requiem and nothing else, for
> there are no readings."

> p478.033 «՚ի ցերեկի երեք ժամուն՝ եկեալ ասասցեն զերիս Ողորմեայսն»
> "At the three hours of the day they come and say the three Ողորմեա." (Great Friday)

We searched every «ժամ» in Volume I. None assigns a reading to one of the three
hours inside Ճաշու. That is why `midday` is one service and not three.

### Is `midday` the Sixth Hour?

No. In English, "midday" prayer usually means the Sixth Hour (Sext). Our "Midday Office"
renders Ճաշու ժամ: the Third, Sixth and Ninth Hours said together, with the day's readings
read once after all three. The print never gives a reading to one of the three hours on
its own. It splits them only on Great Thursday (p475.086–088) and Great Friday
(p478.033–036), and neither split hour has readings of its own. So there is one `midday`
id, and no `third_hour`, `sixth_hour` or `ninth_hour`. Its `hour` is `null` except where
the print times the gathering: 6 on Great Thursday.

What Ճաշու reads depends on the day. On a day with a Liturgy, its readings are the
Liturgy's: they stand under «Ճաշու ժամամուտ», the Liturgy's entrance hymn. On the Lenten
fast weekdays, and the Friday of the Catechumens fast, Ճաշու reads the Book alone, with no
Gospel: the three Ողորմեա, the Book and the requiem (p466.088, the first Monday and Tuesday
of Lent; Jonah on the Catechumens Friday, p463.090–p464.002). Monday to Thursday of the
Catechumens fast have no readings at all, «զի ընթերցմունք ոչ գոն», "for there are no
readings" (p463.081–083), so no `midday` is served on them. The print says outright that
no Liturgy is offered only on Great Monday to Wednesday («ոչ պատարագ մատուցանելոյ»,
p473.094–p474.001); on the other fast weekdays that is our reading of what it prints.

### An hour number gives the time a service starts, and Ճաշու itself moves

When the book prints an hour, it says when people gather. Ճաշու is not tied to
one hour:

> p475.086 «Իսկ ՚ի վեցերորդ ժամուն ժողովեսցին յեկեղեցին … եւ ասասցեն զմնացեալ ողորմեայսն»
> "At the sixth hour let them gather in the church … and say the remaining Ողորմեա."
> (Great Thursday. The Midday readings that follow are read at the sixth hour. The print
> says only "the remaining Ողորմեա"; that the others were said earlier, around the
> penitents' rite at the third hour, p474.087, is our reading, not printed.)

> p550.022 «Իսկ յինն ժամուն … Եւ ժողովեսցին յեկեղեցին … եւ ասիցեն զճաշուն»
> "At the ninth hour … let them gather in the church … and say the Midday office."
> (Jan 5, a fasting eve)

We serve Jan 5's readings as the Ճրագալոյց's Liturgy, `lamplighting` at hour 9
([below](#the-pre-feast-office-is-a-service-and-it-rarely-has-readings)), not as `midday`,
so no day serves `midday` at hour 9.

So the hour and the service are separate facts, and the schema keeps them in
separate fields. `hour` is filled only where the book prints one, about fifteen
places. We do not infer it from custom.

## Services and parts

### The test: the book starts a new service by gathering the people

The book starts each separately timed rite with «ժողովեսցին» ("let them gather").
Each of the following is a `service`:

| Citation | Book | Service | `hour` |
|---|---|---|---|
| p474.087 | «Իսկ ՚ի յերրորդում ժամու ժողովեսցին ՚ի դուռն եկեղեցւոյն վասն արձակելոյ զապաշխարողսն» "at the third hour let them gather at the church door to absolve the penitents" | `absolution_of_penitents` | 3 |
| p478.037 | «Իսկ ՚ի վեցերորդ ժամուն ժողովեսցին ՚ի դուռն եկեղեցւոյն, եւ կատարեսցեն զկարգ Խաչելութեանն» "at the sixth hour … perform the order of the Crucifixion" | `crucifixion` | 6 |
| p476.040 | «Իսկ յերեկոյին ՚ի տասներորդ ժամուն՝ ժողովեսցին ՚ի գաւիթ եկեղեցւոյն եւ կատարեսցեն զկարգ Ոտնալուային» "in the evening at the tenth hour … perform the order of the Washing of Feet" | `washing_of_feet` | 10 |
| p479.031 | «Իսկ ՚ի տասներորդ ժամուն ժողովեալ յեկեղեցին՝ կատարեսցեն զկարգ թաղմանն Քրիստոսի Աստուծոյ» "at the tenth hour … perform the order of the burial of Christ God" | `burial` | 10 |
| p480.013 | «իններորդ ժամուն՝ ժողովեսցին ՚ի սուրբ եկեղեցին» "at the ninth hour let them gather in the holy church" (Great Saturday Ճրագալոյց) | `lamplighting` | 9 |
| p550.022 | as quoted above (Jan 5 Ճրագալոյց; the readings follow «ասիցեն զճաշուն») | `lamplighting` | 9 |
| p531.057 | «յիններորդ ժամուն ժողովեսցին յեկեղեցին» "at the ninth hour let them gather in the church" (the Exaltation's Cross rite, «յառաջ քան զերեկոյին ժամն», "before the evening hour", p531.051) | `elevation_of_the_cross` | 9 |
| p472.004 | «Իսկ յինն ժամուն, ժողովեսցին ՚ի դուռն եկեղեցւոյն» "at the ninth hour let them gather at the church door" (Palm Sunday) | `evening` | 9 |
| p484.052, p504.007, p515.049, p524.007 | «… տասն(երորդ) ժամուն ժողովեսցին / ժողովեալ յեկեղեցին» (Easter, Pentecost, Transfiguration, Assumption) | `evening` | 10 |
| p508.073 | «Յերեկոյին ՚ի տասն ժամուն ելցեն խաչիւ եւ աւետարանաւ … ՚ի թափօր» "in the evening at the tenth hour let them go out with cross and Gospel … in procession" (Etchmiadzin). Not a gathering: the evening starts with its procession, at a stated hour. | `evening` | 10 |

Two of these need a note:

- **Palm Sunday's ninth hour is the evening office.** The gathering moves
  through a procession and the Andastan. It ends with the evening psalms sung in
  the vestibule: p472.036 «Եւ ապա եկեսցեն ՚ի դաւիթն՝ փակեալ ունելով զդուռն
  եկեղեցւոյն. սկսանիցին զԽոնարհեցոն» ("then let them come to the vestibule with
  the church door shut, and begin the Խոնարհեցո").
- **The Exaltation's Cross rite is its own service.** It is timed before the
  evening hour (p531.051), and the ordinary office follows it: p533.042 «Եւ ապա
  զհասարակաց կարգն կատարեսցեն» ("and then let them perform the common order").

The two blessings that follow the Liturgy are also services. The book gives each
its own «կարգ» ("order"), starting after the Liturgy ends, though it does not
say «ժողովեսցին»:

- p458.002 «Իսկ զկնի պատարագին՝ երթիցեն ՚ի ջուրն խաչիւ եւ աւետարանաւ»
  "after the Liturgy let them go to the water with cross and Gospel" →
  `blessing_of_water`.
- p523.050 «Իսկ զկնի պատարագին սկսանիցին կատարել զկարգ օրհնութեան խաղողոյ»
  "after the Liturgy let them begin to perform the order of the blessing of
  grapes" → `blessing_of_grapes`.

### Sections inside a service are parts

The Andastan, the procession, the graves, the Eastertide dismissal and Palm Sunday's
Opening of the Doors have no gathering. The book continues the service already under way («Եւ …», "and …").
They become a `part` of that service, and only where the book prints readings in
them:

| Part id | Book | Example |
|---|---|---|
| `procession` | «ելցեն … ՚ի թափօր» "let them go out in procession" | p484.059 (Easter evening, before John 20:1-18) |
| `blessing_of_the_fields` | «տեառնագրեսցեն զանդաստանն» "let them sign the fields [with the cross]" (Andastan, the four-corners blessing) | p471.069, p472.034 (Palm Sunday, morning and evening) |
| `requiem` | Ps 129 «Ի խորոց», a Gospel, then «Հոգւոցն հանգուցելոց» "[the prayers] for the souls of the departed" | p471.070 «Եւ երթայցեն ՚ի գերեզմանսն» "and let them go to the graves", John 11:1-46, then p471.077 «Զկնի՝ Հոգւոցն հանգուց» (Palm Sunday); also p483.064 Easter, p508.065 Etchmiadzin, p523.036 Assumption, p497.035 |
| `dismissal` | «Արձակման Սաղմոս … Աւետարան» "the dismissal psalm … Gospel" | p484.078 (Easter evening, John 20:19-25), then Eastertide weekdays (p485.015, p485.036) |
| `opening_of_the_doors` | «եկեսցեն ՚ի գաւիթն՝ փակեալ ունելով զդուռն եկեղեցւոյն» "let them come to the narthex, keeping the church's door shut", then «Բացէ՛ք ինձ զդրունս արդարութեան» and «բացցեն զդուռն» (Դռնբացէք, the Opening of the Doors) | p472.036–p473.074 (Palm Sunday evening, after the Andastan; the part opens at the shut door, so it covers the psalmody sung there, p472.038–080, and the door dialogue from p472.081): John 12:12-23 again at the bema (p473.072), then John 12:44-50 by [IR-17](inferred-rules.md#ir-17) |

A **requiem with no readings of its own** gets no `part`. On Lenten weekdays the
requiem follows the day's Book (p466.088 above). Those readings belong to Ճաշու,
so they are `midday` with `part: null`. The requiem `part` applies only where
the book prints a Gospel inside the requiem: Ps 129, the Gospel, then «Հոգւոցն».
Most such requiems sit between the morning Andastan and «Ճաշու ժամամուտ», so their
service is `morning`. Easter has one in the evening too: p484.064 «Եւ սկսանիցին
շարական Հանգստեան … Զկնի Սաղ. ՃԻԹ. … Ի խորոց կարդացի։ Աւետարան Յովհ. Ե. 24»
(John 5:24-30), so that Gospel is `evening`, `requiem`, hour 10.

The procession is a part, not a service. It changes how the people pray, not
when.

### The pre-feast office is a service, and it rarely has readings

«Նախատօնակ» ("pre-feast") is an office of its own. The book names it 22 times, in
21 rubrics, usually as «Յերեկոյին նախատօնակ արա» ("in the evening hold the pre-feast",
e.g. p506.074), with no readings. The print gives it readings only twice. Both
times it starts after the Ճրագալոյց Liturgy ends:

> p480.084 «Իսկ զկնի արձակման պատարագին՝ սկըսանիցին նախատօնակ առնել անպատճառ»
> "after the dismissal of the Liturgy let them begin the pre-feast without fail"
> (Great Saturday, then Matthew 28:16-20)

> p550.084 «Եւ զկնի արձակման պատարագին սկսանիցին նախատօնակ առնել»
> (Jan 5, then Luke 2:8-14)

So those two Gospels are `prefeast`, not `lamplighting`, and both are served, last in
the day. January 5's Luke 2.8-14 comes from the source. The source ends Great Saturday
at the Liturgy's Matthew 28.1-20, so its Matthew 28.16-20 (p480.084–093) is added when
the cache is read (from 3.0.0, `dev/source_corrections.apply_great_saturday_prefeast`).
The Ճրագալոյց's own Liturgy is still `lamplighting`, even though it opens with «Ճաշու
ժամամուտ» (p480.070). Inside a Ճրագալոյց that phrase opens the Liturgy; it does not start a
Midday office.

## Readings the book says are "the morning's"

In twelve places the book does not print a service's readings again. It says the
Liturgy or the evening office reads the morning's, or (Feb 14) the morning reads the
evening's:

| Citation | Day | Book |
|---|---|---|
| p463.051 | Presentation (Feb 14), morning | «ընթեռնուցուն զերեկոյեան գիրքն եւ զաւետարանն» "let them read the evening's Book and Gospel" (the Feb 13 eve's six readings, p462.071–082) |
| p487.006 | Annunciation, Liturgy | «Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն է» "Psalm, Book and Gospel are the morning's" |
| p503.053 | Ascension, evening | «Ընթեռնուցուն զառաւօտեան գիրքն եւ զաւետարանսն» "let them read the morning's Book and Gospels" |
| p508.071 | Etchmiadzin, Liturgy | «Սաղ. եւ Գիրք եւ Աւետարանն առաւօտեանն է» |
| p508.078 | Etchmiadzin, evening | «Ընթեռնուցուն զառաւօտեան գիրքն» |
| p515.050 | Transfiguration, evening | «սկսանիցին կարգաւ զառաւօտեան սաղմոս եւ զգիրքն ընթեռնուլ» |
| p516.041 | Transfiguration day 2, Liturgy | «Գիրք եւ Աւետարան առաւօտեանն է» |
| p516.066 | Transfiguration day 3, Liturgy | «Սաղմոս, Գիրք եւ Աւետարան առաւօտեանն է» |
| p523.044 | Assumption, Liturgy | «Սաղմոս եւ գիրք առաւօտեանն է» (its own Gospel, Luke 2:1-7, follows) |
| p524.010 | Assumption, evening | «Գիրք առաւօտեանն է» |
| p536.006 | Varag (third Sunday after the Exaltation), Liturgy | «Սաղ. գիրք եւ աւետարան առաւօտեանքն են» "Psalm, book and gospel are the morning's" |
| p539.078 | Discovery of the Cross (seventh Sunday after the Exaltation), Liturgy | «Սաղմոս, գիրք, եւ աւետարան առաւօտեանքն են» |

Each reading the book points back to appears **again** in `Services`, as a reading of the
second service with the first reading's `index`. It is **not** listed again in
`ReadingsList` or `ReadingsRefs`, which stay one entry per reading. Without the repeats, the
Liturgies of the Annunciation, Etchmiadzin, the second and third days of the Transfiguration
(p516.041, p516.066), Varag and the Discovery of the Cross would have no readings. The
p487.006 repeat is not paired where the Annunciation falls on Palm Sunday or a great day
([IR-16](inferred-rules.md#ir-16), [above](#ir-16-on-the-five-days)).

<a id="the-assumptions-nine-days"></a>**The Assumption's nine days (printed, p524.087–093).**
After the feast (p523.001) and its second and third days (p524.030, p524.060), the print
says: «Եւ այսպէս երիցս անգամ կրկնեա զերիս պատկերս՝ որ լինի ինն օր» (p524.087–089),
"and so repeat the three patterns three times, which makes nine days". Then it says which
items are repeated: «Առաւօտու երգ, սաղմոս, աւետարան, ճաշու ժամամուտ, շարական, գիրք եւ
աւետարան այնք են, որք ՚ի վերոյ դրեցան» (p524.090–093), "the morning song, psalm and
Gospel, and the Midday's entrance, hymn, Book and Gospel are the ones set above". The
evenings get hymns only (p525.001–006). So the fourth and seventh days, which repeat the
feast's day, read:

- the feast's morning Gospel, Luke 1:26-38, at the `morning` office, with no part;
- the feast's Midday Book, which is the morning's three (p523.044: Song 4:9-15 with the
  addition, Isaiah 7:10-16, Galatians 3:29-4:7), and its Gospel, Luke 2:1-7, at the
  `midday`, once each.

The Midday sings the morning's psalm too, with `basis` `reread` (131:8, the morning's
`index`). The rubric names no Midday psalm: its list for the Midday is the entrance, hymn,
Book and Gospel (p524.090–093), and the 1967 Ճաշոց lists the same (Ճաշոց PDF
p631.043–045). But the Book it names is "the morning's" by the feast's Midday clause
«Սաղմոս եւ գիրք առաւօտեանն է» (p523.043–044; Ճաշոց PDF p624.030–031), the same clause
that gives the Midday the morning's psalm, so the psalm is served with the Book. The
calendars to hand print no psalms and cannot settle it.

We follow the rubric as printed. It names, for the morning, the song, the psalm and the
Gospel, and no Book and no Andastan. So the feast's morning Book and the blessing of the
fields (p523.019–029) are not read on these days, and nor is the requiem's John 11:1-46.
The rubric does not repeat the blessing of grapes either, nor the evening at the tenth
hour, which reads the morning's Book again (p524.010) with Luke 1:39-56 and a second
Andastan. Every reading has basis `rubric`, and none is read twice. One point rests on the
list being complete: the rubric names no Book for the morning, so none is served there. We
read the list as complete because days 2 and 3 print no morning Book either (p524.030–039,
p524.060–067). Adding the feast's Book to the morning would need an inferred rule, and
none is adopted. The pairing still gives these days the feast's printed day, because they
serve five of its readings. So `dev/print_pass/services.nine_days` (`NINE_DAYS`) drops that
day's extras and places the five readings by the rubric. It is the print, not an inferred
rule.

It applies on 1,218 days in 1924–2532 (609 of each) and 54 in 2001–2027. `ReadingsList` is
the same five readings in the same order. `Services` lists 6 fewer entries a day (7,308 in
all), because the three Books are no longer read in the morning, nor again in the
evening. The fifth and eighth days repeat the second day, and the sixth and ninth the
third. Those printed days give only a morning Gospel and a Midday, so they need nothing
here. The calendars to hand agree. Antelias prints an abridged form of the rubric, with no
Book and no hymn, in each year to hand, 2020–2025 («Մինչեւ ցիններորդ օրն այսպէս երիցս անգամ
կրկնեա զառաւօտու երգսն, զՍաղմոսն, զԱւետարանսն եւ զՃաշու ժամամուտսն», Անթիլիաս 2022,
l. 4746–4750), and Etchmiadzin prints the rubric's first sentence («Այսպէս կրկնեա երիցս
զերիս պատկերս», Էջմիածին 2025, l. 4188–4189). Antelias 2022 lists these four readings under
«Ճշ. ընթ.» on both days (l. 4754–4765, l. 4791–4796), with evening hymns only. Etchmiadzin
2025 lists them on the seventh day, with an evening of hymns only (l. 4234–4247), and gives
no readings on the fourth (l. 4190–4207). sacredtradition.am serves the same readings,
without the Song addition, and gives no services.

So the contiguity test reads: where a day's readings come from one printed day, each
service's readings are together and in the book's order. A day that reads two printed days
(a fixed feast on a movable one) lists each day's readings in turn, and its services follow
the order above. `tests/test_reading_services.py` pins the days whose `Services` reach a reading
before one `ReadingsList` lists earlier (Easter week, the Ascension, and the Annunciation in
Easter week), and the days where a part recurs inside a service. The Assumption's fourth and
seventh days are no longer among the first: the nine-day rubric reads their readings in list
order (`TestTheAssumptionsNineDays`).

A reading the book **prints** twice in one day, where the source serves it once, appears
again the same way: Easter's Mark 16:2-8 (midday), Acts 1:1-8 and John 20:1-18
(evening); Pentecost's Acts 2:1-21 (midday, evening) and John 14:15-24 (dismissal);
Ascension's Acts 1:1-14 (morning Andastan).

**"Book" includes the Epistle.** In these rubrics «գիրք», "Book", is read as every reading
before the Alleluia: the Old Testament readings and the Apostle. So where the book says
"Psalm, Book and Gospel are the morning's", the second service reads all the morning's
readings again, the Epistle included. The print does not name the Epistle in these
rubrics; this is our reading. The print's layout supports it at the Assumption (p523.043–045):
"Psalm and Book are the morning's", then the Alleluia, then the Liturgy's own Gospel, Luke
2:1-7. In a Liturgy the Alleluia follows the Epistle, so "Book" there must include
Galatians 3:29-4:7, or that Liturgy would read no Epistle. Where it matters:
- the Discovery of the Cross (p539.075–078): its Midday reads again Wisdom 14:1-8, Isaiah
  33:22-34:1, 1 Corinthians 1:18-24 and Matthew 24:27-36;
- Varag (p536.005–006): Proverbs 3:18-26, Isaiah 65:22-25, Galatians 6:14-18 and Matthew
  24:30-36;
- the Annunciation (p487.005–006).

Elsewhere the print heads only the first Old Testament reading «Գիրք» (for example p542.045,
p543.020). Read so narrowly, these Liturgies would have no Epistle; hence the reading
above.

<a id="ir-26-the-midday-on-ir-18s-days"></a>**The Midday on IR-18's days
([IR-26](inferred-rules.md#ir-26), an inferred rule, adopted 2026-12-27).** The Birth of the
Virgin, the Presentation of the Virgin and the Conception close their Midday with "the day's
Book" (p527.084–086, p543.038–041, p546.015–017). On a Saturday, and for the Conception on a
Monday, Tuesday or Thursday, [IR-18](inferred-rules.md#ir-18) reads the feast alone, so there
is no day's Book. The print does not say what the Midday reads then; the Ճաշոց says, for the
same canons, that the morning's Book and Gospel are read (Ճաշոց PDF p655.071–072,
p746.082–083, p770.049–051; its Wednesday is not followed, since the print's Wednesday has
its own pair, IR-19 withdrawn). So on these days the Midday reads all the feast's morning
readings again, the Epistle included, as above: the Birth's four, the Presentation's seven,
the Conception's four. They are `extras` of `reading_services.json` whose `line` is the
canon's Midday rubric (p527.086, p543.040, p546.017) and whose `of` is the morning row,
with `basis` `inferred`, and in `Services` a `midday` group of items with the morning items'
indices. `ReadingsList` and `ReadingsRefs` do not change. The Birth and the Conception share
their observance ids with the Friday, which reads the day's pair after the feast, so their
extras carry `"last": true`: they apply only where the reading they follow is the day's
last. 521 days in 1924–2532 (23 in 2001–2027), 2,348 items (104).

## The register

[`reading-services.tsv`](reading-services.tsv) has one row per printed reading of
[`print-citations.tsv`](print-citations.tsv) (and the few that file does not read), with
its `service`, `part` and `hour` and the `day` line that opens its printed day. `rubric`
is the line that sets the service and hour, and `part_rubric` the line that sets the
part, so a part row cites both. `rule` says what sets the service:

| `rule` | rows | the service comes from |
|---|---|---|
| `rubric` | 1,472 | a service word or a stated gathering in the print |
| `office_items` | 54 | morning-office items before the reading, with no service word (below) |
| `reread` | 50 | one of the twelve rubrics above that read a service's readings again; one row per reading (`repeat_of`) |
| `default` | 12 | nothing printed: the Liturgy's readings (below) |

`note` says why where a row needs it, and names each inferred rule the row's service or
part rests on, «inferred rule IR-n: …»: IR-13 on the `office_items` rows, IR-14 on the `default`
rows, IR-15 on the Andastan rows whose part the print does not place and on the
procession and requiem readings it keeps out of the Andastan, IR-16 on the Annunciation's seven and
their Midday re-read, IR-17 on Palm Sunday's door Gospel, and IR-26 on the morning rows of
the Birth of the Virgin, the Presentation of the Virgin and the Conception, which it reads
again at Midday on IR-18's days ([inferred-rules.md](inferred-rules.md#service-labels-80)). IR-20 (Palm Sunday's two Song
readings) and IR-21 (the Holy Forefathers' Genesis and 1 Samuel) are named too: they decide
the reading's verses, not its service. The note is not served. IR-17's
`inferred` entry, John 12:44-50, has no register row of its own: `ir17` lists it under the
door row p473.072–073, and that row's note names the rule.

`reading_services.json` carries the same fact as each reading's `basis`. [`service-catalog.tsv`](service-catalog.tsv) names the
ids in English and Armenian. `python -m dev.print_pass.services --draft` writes the
register from the book text by the rules in `dev/print_pass/services.py`; a decision is an
edit there, then a redraft and a review of the diff. `python -m dev.print_pass.services`
projects both into `armenian_lectionary/data/` (`reading_services.json`,
`service_catalog.json`), pairing every kind of day the engine serves in 1924–2532 with
its printed days. `tests/test_reading_services.py` holds the two in step.

How the draft reads the rubrics, beyond the sections above:

- The scans put two leaves out of order (Ascension's, scan pp. 502–503, and Pentecost's,
  pp. 496–497); the text is read in the book's order.
- A day starts at a weekday, a canon («Կանոն»), an ordinal day or feast («Երկրորդ
  աւուր», «Երրորդ տօն»), «Ապա սրբոյն …», or a line listed in `DAY_STARTS`.
- **How we read the Andastan** (a reading of the book, not a printed rule;
  [IR-15](inferred-rules.md#ir-15)): it holds the
  readings after the last psalm before «տեառնագրեսցեն զանդաստանն», unless a part starts
  after that psalm. So where a procession is followed at once by a psalm and then the
  readings, the readings are the Andastan's, not the procession's. For example: the
  mornings of Etchmiadzin, Transfiguration, Assumption, Ascension, Pentecost and the
  Exaltation (p531.014); the evenings of Ascension, Assumption and Etchmiadzin (p508.075);
  and the Eastertide Sundays' processions (p489.026, p491.001, p492.038, p492.063,
  p494.019, p498.057, p498.086).
- **`office_items` (54 rows).** Where no service word precedes a day's first readings, but
  morning-office items do («ահ.», «Հարց», «Մեծ.», «Մկք.», «Իւղաբերից աւետարան»), those
  readings are `morning` (see "The first reading of a day with no rubric" below). The book
  does not say "morning" there; the items are the morning office's, so this is our
  reading of the book
  ([IR-13](inferred-rules.md#ir-13)).
  Such rows have `rule` `office_items`, and `rubric` names the items' line.
- **`default` (12 rows).** A day that prints a Liturgy's readings (an Apostle, an
  Alleluia) after morning-office items, with no «Ճաշու» or «Առաւօտու» after them, reads
  them at `midday` (p525.053, and the days of the Fast of the Nativity and Theophany,
  p549.033–034). They have no rubric
  ([IR-14](inferred-rules.md#ir-14)).
- A reading starts where its book is named, so a rubric earlier on the same line governs
  it («Արձակման աւետարան Մարկ. Ա. 14», p488.018). «Արձակման աւետ.» is the dismissal too.
- A gathering the book times or names (`STARTS`) covers its line, so «Իսկ յերեկոյին ՚ի
  տասներորդ ժամուն … Ոտնալուային» is the Washing of Feet, not the evening.
- Service words inside a reading's opening words («Եւ եղեւ յառաւօտու», Exodus 14:24) or
  inside a note on the season (p498.009) start nothing (`NOT_RUBRICS`).

No reading in 1924–2532 has no service, so `DECLINED` is empty. A lone reading the pairing
finds only on another observance's printed day gets no service from that day, which says
nothing about it. Palm Sunday's John 12:44-50 is one: the book prints it only on the
Wednesday after Second Palm Sunday (p499.056). [IR-17](inferred-rules.md#ir-17) gives it the
Opening of the Doors (`ir17`, basis `inferred`). Etchmiadzin's evening Gospel was the other,
until the source's Matthew 14:27-36 was corrected to the print's Matthew 24:27-35
(p508.079-080), which takes its printed service.

The rule is mechanical, and `DECLINED` must state each case it finds, or the build
fails. A printed day "belongs" to the observances of the days that take most of their
readings from it. Two or more readings from another printed day are that day's Liturgy,
read as well (the Advent weekday's on Nov 21, the Nisibis Friday's on Dec 9), and keep
its service.

## The first reading of a day with no rubric

Some days print their first Gospel without a service word. Where the book
abbreviates the morning rubric, the reading is `morning`: p458.090 «Չորրորդ
աւուր առաւօ.» ("fourth day, morning", Nativity octave), and «առա.» on the days
after it. On the Lenten Sundays the first Gospel comes among morning-office
items («ահ.», «Մեծ.», «Մկք.») before «Ճաշու», so it is `morning` too. The Ճաշոց
agrees: its annotation is «Առաւօտեան Աւետարան», "Morning Gospel", as Companion
shows. That is a cross-check only.

## The catalog

| id | Book's word | en |
|---|---|---|
| **service** | | |
| `night` | ՚ի գիշերին | Night Office |
| `morning` | Առաւօտու | Morning Office |
| `midday` | Ճաշու | Midday Office |
| `evening` | Յերեկոյին | Evening Office |
| `rest` | Հանգստեան ժամ («ՀԱՆԳՍՏԵԱՆ ԺԱՄՈՒՆ», Ժամագիրք p437.001) | Rest Office |
| `lamplighting` | Ճրագալոյց | Lamplighting |
| `prefeast` | Նախատօնակ | Pre-feast Office |
| `absolution_of_penitents` | արձակել զապաշխարողսն | Absolution of Penitents |
| `washing_of_feet` | կարգ Ոտնալուային | Washing of Feet |
| `crucifixion` | կարգ Խաչելութեանն | Crucifixion Service |
| `burial` | կարգ թաղմանն | Burial Service |
| `elevation_of_the_cross` | the rite at p531.051–p533.042 | Elevation of the Cross |
| `blessing_of_water` | the water rite at p458.002 | Blessing of Water |
| `blessing_of_grapes` | կարգ օրհնութեան խաղողոյ | Blessing of Grapes |
| **part** | | |
| `procession` | ՚ի թափօր | Procession |
| `blessing_of_the_fields` | անդաստան | Blessing of the Fields |
| `requiem` | Հոգւոց | Requiem |
| `dismissal` | Արձակման | Dismissal |
| `opening_of_the_doors` | Դռնբացէք (no heading in the print or the Ճաշոց; from «Բացէք ինձ զդրունս», p472.086 and p473.064, and «բացցեն զդուռն», p473.067) | Opening of the Doors |

Notes on the English:

- Ճրագալոյց is "Lamplighting" and not "Candlelight", because ճրագ means lamp and
  մոմ means candle.
- Անդաստան is "field". Parishes often call the rite "the Blessing of the Four
  Corners".
- Not every hy name is the book's own word. The book's: Ճրագալոյց, Նախատօնակ, Թափօր
  («՚ի թափօր»), Անդաստան («զանդաստանն»), and the first word of Ճաշու ժամ («Ճաշու
  ժամամուտ»). Built from the book's words: Խաչելութեան կարգ and Թաղման կարգ («զկարգ
  Խաչելութեանն», «զկարգ թաղմանն»), Ոտնլուայ (the book has «Ոտնալուային», p476.042),
  Արձակում (the book heads it «Արձակման», p484.078), and Առաւօտեան ժամ and Երեկոյեան ժամ
  (the book's «առաւօտեան», «երեկոյեան», with ժամ). Ours, not in Vol. I: Գիշերային ժամ,
  Արձակումն ապաշխարողաց (the book: «արձակելոյ զապաշխարողսն»), Խաչվերացի կարգ,
  Ջրօրհնէք, Խաղողօրհնէք and Հոգեհանգիստ. The spellings wait on the maintainer; the
  catalog TSV settles them.

Offices the book names but never with readings get no id: Արեւագալ,
Խաղաղական, and the «հասարակ ժամ», "common hour". Հանգստեան has one, `rest`, since 3.1.0:
the Տօնացոյց prints no reading for it, but the Ժամագիրք prints its Gospel
([above](#the-rest-hours-gospel-and-the-last-gospel)), and the group holds only that.

## Dates

A reading is served on the date the Տօնացոյց gives its service, including night
vigils, which stay on the feast's date. p462.056 dates the Presentation's eve
block «Ի փետրուարի 13 աւուր. յերեկոյին» ("on the 13th of February, in the
evening"), so it is served on Feb 13. Feb 14 reads those six readings again as its
morning's: p463.051 «ընթեռնուցուն զերեկոյեան գիրքն եւ զաւետարանն» ("let them read
the evening's Book and Gospel"), so on Feb 14 they appear again in `Services`, under
`morning`. This is the opposite of Catena's
Coptic data, which lists an eve's Vespers under the feast it leads into. Parishes
usually hold night vigils the evening before; the date still follows the book.

## Mapping to clients

The book's ids map to a client's groups in a table like this one. Each table lives beside
its client's integration docs, not in the API. A client walks `Services`, maps each
group's `id` (and each reading's `part.id`) to its own key, and fills its slots from
`ReadingsRefs[index].kind`.

Key the table on `(service, part)`, not on the service alone: Easter's evening has five
Gospels, across the procession, the requiem, the Andastan and the dismissal, so one
`gospel` slot cannot hold them. Each part needs its own entry (for Catena, its own
`service_titles` entry).

| Our `(service, part)` | Catena group (proposed) |
|---|---|
| `(night, —)` | none: Catena has no key for it, to agree with Catena |
| `(morning, —)` | `matins` |
| `(morning, —)`, items of type `office_gospel` | `matins`: the Myrrhbearers' and Healing Gospels, each its own `service_titles` entry if the client shows them (`OfficeGospels[].kind`) |
| `(morning, procession \| blessing_of_the_fields \| requiem)` | `matins`, each part its own `service_titles` entry |
| `(midday, —)` | `liturgy` |
| `(midday, —)` or `(lamplighting, —)`, the `office_gospel` item of `kind` `last_gospel` | `liturgy`: the Last Gospel, its own `service_titles` entry if the client shows it |
| `(evening, —)` | `vespers` |
| `(evening, procession \| requiem \| blessing_of_the_fields \| dismissal \| opening_of_the_doors)` | `vespers`, each part its own `service_titles` entry |
| `(lamplighting, —)` | `liturgy` (Eve Liturgy); an eve (below) |
| `(prefeast, —)` | a named service with its own `service_titles` entry (Pre-feast Office); an eve (below) |
| `(rest, —)` | a named service with its own `service_titles` entry (Rest Office; compline), or none: it holds only the Rest hour's Gospel |
| the seven rites, each `(rite, —)`: `absolution_of_penitents`, `washing_of_feet`, `crucifixion`, `burial`, `elevation_of_the_cross`, `blessing_of_water`, `blessing_of_grapes` | a named service with its own `service_titles` entry |

The rows cover all 14 service ids of [the catalog](#the-catalog) and every `(service,
part)` pair served in 1924–2532 (22). A slot holds a list, not one reading: a Midday often
has several Old Testament readings (the Holy Forefathers' Midday has fifteen), and a few
have two Gospels.

Collisions are the client's to resolve, in its table:

- `midday` and `lamplighting` both map to `liturgy`. No day in 1924–2532 has both today;
  a client's table should still say which wins.
- `night` has no Catena key.

Catena lists an eve's Vespers under the feast it leads into. To do the same, a client moves
only the eves to the next day ([Dates](#dates)):

- February 13's `evening`, which the print dates as the Presentation's eve (p462.056);
- the `lamplighting` and `prefeast` groups, on January 5 (the eve of the Nativity and
  Theophany) and Great Saturday (the eve of Easter).

Every other `evening` is the day's own and stays on its date: Easter Sunday's evening (at
the tenth hour) is Easter's, not Easter Monday's. So are the evenings of Pentecost, the
Transfiguration and the Assumption, and the dismissal Gospels of the Eastertide evenings.

### Not served yet

What a client like Catena needs and 3.0.0 does not serve. Each would come as a new key or a
new parameter, under the forward-compatibility rules above; none changes what 3.0.0 serves.

| Need | Today | Later |
|---|---|---|
| The night office's Rest and Crucifixion Gospels (Ժամագիրք p213–224) | not served (the Rest hour's Gospel and the Last Gospel are, since 3.1.0) | new `kind` values of `OfficeGospels` |
| A psalm in every service | served since 3.1.0 where the print cues one in a service that reads something (items of type `psalm`, into `Psalms`); a cue in a service that reads nothing that day is not | the cues in services without readings |
| One chapter per item | a reading may cross a chapter; the client splits it by its own Bible's verse counts | a new key with per-chapter pieces |
| RSV numbering (Catena's Bible) | `alignment` under `en` is the KJV's | a new parameter or a new `numbering` value, never a change to `en` |
| A date-level "is this a fast day" | `is_fast` marks an observance, not the date | `Calendar` (reserved, top level) |
| The service and part ids and names without sweeping dates | in the wheel (`data/service_catalog.json`) and the repository (`service-catalog.tsv`), not in the hosted API | a new endpoint |

## Where this differs from Companion

Companion (companion.achrct.org) takes its labels from the Ճաշոց. Where it
disagrees with the readings above, the disagreement is logged in the
maintainer's Companion notes and never served. Examples are the Jan 5 Ճրագալոյց
Gospel under Morning, and the Exaltation's ninth-hour rite split three ways.
