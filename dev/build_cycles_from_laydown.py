"""Build ``armenian_lectionary/data/second_volume_cycles.json`` from the Second Volume laydown.

Input: ``docs/sources/second_volume_laydown.tsv`` -- one row per printed day of the
Tonatsoyts Second Volume (pp.557-639) that names a canon of the movable saint pools, with
the line ids it was read from (grabar-ocr book-wide run, 2026-12-04), and the printed rows
that move or join a feast outside the pools (verification-verify-second-volume.md, section
6.3). That table is the digitization; this script only lays it onto year-types. It reads nothing else, so it needs
neither the OCR nor the ground-truth cache, and it supersedes
``dev/build_second_volume_cycles.py`` (which read the old OCR's English translation).

Output shape, per Easter month-day (the engine matches a civil year's Gregorian Easter to
the section printing that Easter date)::

    { "MM-DD": [zone, saint_id, [observance ids of the canons the line names, in order]] }
    { "MM-DD": {"common": <record or null>, "leap": <record or null>} }   # where they differ

Two variants of the record:

* a row whose first-named canon is not a pool saint is ``["FV", canon_id, [ids]]``: the
  day's readings are that canon's own, which the engine holds elsewhere
  (``engine._SECOND_VOLUME_FEAST_CANONS``), not in ``saint_readings.json``;
* a row the print does not have, resting on an inferred rule (``basis`` starts ``not
  printed: inferred rule IR-n``), carries the rule's id as a fourth element, so the engine
  can say what the day rests on.
* a feast row whose rubric reads another canon's Book and Gospel (the laydown's ``reads``,
  empty on every other row) carries that canon as a fifth element, after the fourth
  (``null`` on a printed row): ``["FV", "abgar_the_witness_and_king",
  ["abgar_the_witness_and_king"], null, "theodosius_and_the_children"]``. The engine serves
  its readings in every year type (``engine._serve_second_volume_reads``). The canon must be
  one ``engine._SECOND_VOLUME_FEAST_CANONS`` holds.

How a year-type is assembled (preface, Third, p555.057-073; section Ք, p639.042-046):

* a common year reads its own section for the whole year;
* a leap year carries two letters. January and February are read from the section of the
  FIRST letter -- the next Easter date -- and March onward from its own (the LAST letter).
  A leap year with Easter April 25 reads January and February from section Ք;
* a row with ``parity = leap`` replaces the section's ordinary row in a leap year. These are
  the notes printed in small type under nine letters; each names the pair it applies to.

Run:  python dev/build_cycles_from_laydown.py [--check]
"""
import csv
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import armenian_lectionary.engine as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LAYDOWN = os.path.join(HERE, os.pardir, "docs", "sources", "second_volume_laydown.tsv")
OUT = L.SECOND_VOLUME_CYCLES_PATH
LEAP_ONLY = "04-26"     # section Ք: no Easter of its own, the first letter of ՔՓ
FEAST_ZONE = L._SECOND_VOLUME_FEAST_ZONE

# observance (canon) id -> saint identity in saint_readings.json. The head canon of a line
# supplies the day's readings; Gordius and Theodoron never head a line.
SID = {
    "peter_the_patriarch_blaise": "peter_the_patriarch",
    "theodosius_and_the_children": "theodosius_and_the",
    "cyricus_and_his_mother": "cyricus_and_his",
    "vahan_of_goghtn": "vahan_of_goghtn",
    "hermit_sts_tryphon_barsauma": "hermits_saints_triphon",
    "fathers_athanasius_and_cyril": "fathers_saints_athanasius",
    "eugenia_the_virgin_and_family": "eugenia_the_virgin",
    "gregory_the_theologian": "gregory_of_theologian",
    "eugenius_macarius_valerius_candidus": "eugenios_makarios_valerian",
    "andrew_the_general_and_martyrs": "andrew_the_general",
    "adrian_and_his_wife": "adrian_and_his",
    "abraham_and_khoren_moneyless": "abraham_and_khoren",
    "cyprian_martyrs_and_virgins": "cyprian_the_bishop",
    "athenogenes_the_bishop_disciples_martyrs": "athenogenes_the_bishop",
    "forefathers_adam_abel_seth": "forefathers_adam_abel",
    "gregory_the_illuminator_sons_and_grandsons": "gregory_the_illuminator",
    "maccabees_eleazar_the_priest": "maccabees_eleazar_the",
    "twelve_prophets_hosea_amos": "twelve_prophets_hosea",
    "sophia_and_her_three_daughters": "sophia_and_her",
    "thaddeus_and_sandoukht": "thaddeus_apostle_of",
    "200_fathers_ephesus": "200_fathers_of",
    "150_fathers_constantinople": "150_fathers_participating",
    "sahak_i_the_parthian": "sahak_i_the",
}
ANTON = {"PN": "hermits_saints_anton", "Tr": "hermit_saints_anton"}
ZONE_BY_MONTH = {1: "PN", 2: "PN", 7: "Tr", 8: "Tr", 9: "As", 11: "Ex"}
# The source prints Abraham and Khoren's line with Theodore (Asdvadzadour) as one observance.
JOINED = {("abraham_and_khoren_moneyless", "asdvadzadour_the_martyr"):
          "abraham_and_khoren_moneyless_with_asdvadzadour"}


def _feast_record(canons):
    """A row whose head is not a pool saint: its canon is named, not a saint_readings id."""
    head = canons[0]
    if head not in L._SECOND_VOLUME_FEAST_CANONS:
        raise SystemExit(f"laydown row headed by {head!r}: neither a pool saint (SID) nor "
                         f"a canon engine._SECOND_VOLUME_FEAST_CANONS can read")
    return [FEAST_ZONE, head, list(canons)]


def _record(date, canons, rule=None, reads=None):
    for canon in [*canons, *([reads] if reads else [])]:
        if canon not in L._OBSERVANCE_CATALOG:
            raise SystemExit(f"laydown canon {canon!r} is not an observance id")
    rec = (_pool_record(date, canons)
           if canons[0] in SID or canons[0] == "hermit_st_anton" else _feast_record(canons))
    if reads:
        if rec[0] != FEAST_ZONE or reads not in L._SECOND_VOLUME_FEAST_CANONS:
            raise SystemExit(f"laydown row {date} reads {reads!r}: not a canon "
                             f"engine._SECOND_VOLUME_FEAST_CANONS can read")
        return rec + [rule, reads]
    return rec + [rule] if rule else rec


def _pool_record(date, canons):
    month = int(date[:2])
    head = canons[0]
    want = ZONE_BY_MONTH[month]
    readings = L._SAINT_READINGS
    if head == "hermit_st_anton":
        zone = want if want in ANTON else "Tr"
        sid = ANTON[zone]
    else:
        sid = SID[head]
        zone = want if sid in readings.get(want, {}) else next(
            z for z in ("PN", "Tr", "As", "Ex") if sid in readings.get(z, {}))
    ids, i = [], 0
    while i < len(canons):
        pair = tuple(canons[i:i + 2])
        if pair in JOINED:
            ids.append(JOINED[pair])
            i += 2
        else:
            ids.append(canons[i])
            i += 1
    return [zone, sid, ids]


def _rule(basis):
    """The inferred rule a row rests on (``"IR-1"``), or None for a printed row."""
    m = re.match(r"not printed: inferred rule (IR-\d+)", basis)
    return m.group(1) if m else None


def load_laydown(path=LAYDOWN):
    """{section easter md: {"both": {date: (canons, rule, reads)}, "leap": {...}}}"""
    sections = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            key = row["easter_md"] or LEAP_ONLY
            sec = sections.setdefault(key, {"both": {}, "leap": {}})
            if row["date"] in sec[row["parity"]]:
                raise SystemExit(f"duplicate laydown row: {row['taregir']} {row['date']} "
                                 f"{row['parity']}")
            sec[row["parity"]][row["date"]] = (row["canons"].split("+"),
                                               _rule(row["basis"]), row["reads"] or None)
    return sections


def _next_md(md):
    d = datetime.date(2023, int(md[:2]), int(md[3:])) + datetime.timedelta(days=1)
    return f"{d.month:02d}-{d.day:02d}"


def build(sections):
    out = {}
    for md in sorted(k for k in sections if k != LEAP_ONLY):
        own = sections[md]
        first = sections[_next_md(md)]          # the leap year's first letter
        common = dict(own["both"])
        leap = {d: c for d, c in {**first["both"], **first["leap"]}.items() if d < "03"}
        leap.update({d: c for d, c in {**own["both"], **own["leap"]}.items() if d >= "03"})
        cyc = {}
        for date in sorted(set(common) | set(leap)):
            c = _record(date, *common[date]) if date in common else None
            lp = _record(date, *leap[date]) if date in leap else None
            cyc[date] = c if c == lp else {"common": c, "leap": lp}
        out[md] = cyc
    return out


def main():
    data = build(load_laydown())
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    if "--check" in sys.argv:
        with open(OUT, encoding="utf-8") as fh:
            ok = json.load(fh) == data
        print("up to date" if ok else "STALE: rebuild second_volume_cycles.json")
        sys.exit(0 if ok else 1)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {OUT}: {len(data)} Easter dates, "
          f"{sum(len(v) for v in data.values())} dated entries")


if __name__ == "__main__":
    main()
