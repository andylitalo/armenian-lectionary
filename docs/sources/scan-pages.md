# Scan pages and printed pages

A line id (`p487.017`) is a page and line of the grabar-ocr book-wide run of the Տօնացոյց,
4th edition, St. James Press, Jerusalem, 1915 (`book.bookwide.txt`, its page `page_0487`).
Its page is the page of the **scanned PDF** of that printing, not the number printed on the
page. Other printings were made from the same plates but bound differently, so they number
the pages differently again (#89). To find a line id in another printing, go by the words
or the section heading, not the page number.

In the 1915 Jerusalem printing the scan runs four pages ahead of the printed numbers
throughout the Տօնացոյց (scan pp.453–643): **printed page = scan page − 4**. A page with
no printed number still takes its place in the count, so the offset never changes.

| Scan pages | Printed pages | What is there |
|---|---|---|
| 453–457 | (no number; 449–453) | Volume I's title pages (453–454), a blank page, an ornamented page, the opening of the canon of the Theophany and Nativity (457) |
| 458–480 | 454–476 | |
| 481–483 | (no number; 477–479) | a blank page, an ornamented page, the opening of the Resurrection canon |
| 484–494 | 480–490 | |
| 495–497 | (no number; 491–493) | the same, for the Pentecost canon |
| 498–500 | 494–496 | |
| 501–503 | (no number; 497–499) | the same, for the Ascension canon |
| 504–513 | 500–509 | |
| 514–515 | (no number; 510–511) | an ornamented page and the opening of the Transfiguration canon |
| 516–520 | 512–516 | |
| 521–523 | (no number; 517–519) | a blank page, an ornamented page, the opening of the Assumption canon |
| 524–528 | 520–524 | |
| 529–531 | (no number; 525–527) | the same, for the Exaltation of the Cross canon |
| 532–551 | 528–547 | |
| 552–555 | (no number; 548–551) | a blank page, Volume II's title pages (553–554), the opening of its preface (555) |
| 556 | 552 | |
| 557 | (no number; 553) | the opening of the Second Volume's first year-type section |
| 558–643 | 554–639 | |

So, for example, the 532-year table of the Great Paschal cycle is printed p.637 and is
scan p.641 ([`great_paschal_cycle_index.md`](great_paschal_cycle_index.md)), and p487.017
is on printed p.483.

**How this was checked** (2026-12-25). grabar-ocr's layout review stores each page's printed
number as a page element (`page_number` in `data/verified_lines/page_NNN.json`). Its value
is pre-filled as scan − 4, so it is not independent evidence. The printed digits were
therefore read by eye from the page images (`data/pages/NNN.pdf`) for all 164 numbered pages
in scan pp.453–643: every one reads scan − 4. The 27 pages without a number were checked at
the head and the foot of the page: none prints one. The first lines of those pages, in
`book.bookwide.txt`, give the "What is there" column. The rest of the scanned volume (the
Psalter and the Book of Hours, scan pp.1–452) is not part of the Տօնացոյց and is not
covered here.
