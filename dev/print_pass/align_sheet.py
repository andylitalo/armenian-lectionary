"""The alignment review sheet: for each register row a reviewer must read, the words that
decide it.

    python -m dev.print_pass.align --sheet PATH

For each served sub-reference with a row that is not ``auto``: each printing's line, its
incipit and explicit as printed, the 1895 verse at the served numbers and where the words
were found, and the KJV and Nor Ejmiatsin verses at the mapped ends with one verse either
side. Verses are cut to their opening (at a start) or their close (at an end).

The sheet quotes the witness texts, which are not ours to publish: write it outside the
repository (the church workspace keeps it under ``docs/lectionary-verification/``).
"""
from __future__ import annotations

from collections import defaultdict

from . import align, align_witness as wit

_CUT = 110


def _clip(text: str, where: str) -> str:
    text = text or ""
    if len(text) <= _CUT:
        return text
    return text[:_CUT] + " …" if where == "start" else "… " + text[-_CUT:]


def _verse(vm: dict, cv: tuple[int, int] | None, where: str) -> str:
    if not cv or cv not in vm:
        return "—"
    return _clip(vm[cv].text, where)


def _neighbours(vm: dict, cv: tuple[int, int]) -> list[tuple[int, int]]:
    keys = wit.ordered(vm)
    if cv not in vm:
        return [cv]
    i = keys.index(cv)
    return keys[max(0, i - 1):i + 2]


def _target_lines(book: str, rng: str, lang: str) -> list[str]:
    pieces = align.parse_cell(rng)
    if not pieces:
        return [f"    {lang}: {rng or '—'}"]
    out = [f"    {lang} {rng}"]
    for p in pieces:
        if p.armenian:
            vm = wit.arak(book)
        elif lang == "kjv":
            vm = wit.kjv_book(p.code)
        else:
            vm = wit.ne(align.HEADS.get(p.code, book))
        for where, cv in (("start", (p.c1, p.v1)), ("end", (p.c2, p.v2))):
            for k in _neighbours(vm, cv):
                mark = ">" if k == cv else " "
                out.append(f"     {mark}{where[0]} {k[0]}:{k[1]}  {_verse(vm, k, where)}")
    return out


def entry(rows: list[dict], printed: dict) -> list[str]:
    r0 = rows[0]
    ref = align.served_ref(r0["served"])
    book = ref["book"]
    s = (ref["start_chapter"], ref["start_verse"])
    e = (ref["end_chapter"], ref["end_verse"])
    A = wit.arak(book)
    out = [f"## {r0['served']}"]
    seen = set()
    for r in rows:
        out.append(f"  - {r['line'] or '(no printing)'} ids={r['ids'] or '-'} check={r['check'] or '?'}"
                   f" words={r['words'] or '-'} grabar={r['grabar'] or '-'} to={r['to'] or '-'} {r['flags']} kjv={r['kjv']} {r['kjv_fit']} "
                   f"ne={r['ne']} {r['ne_fit']}")
        if r["note"]:
            out.append(f"    note: {r['note']}")
        pc = printed.get(r["line"])
        if pc:
            out.append(f"    print: «{pc.from_printed} {pc.incipit[:80]}» … «{pc.to_printed} "
                       f"{pc.explicit[-80:]}»")
        for piece in align.parse_cell(r["grabar"]) or []:
            a, b = (piece.c1, piece.v1), (piece.c2, piece.v2)
            for where, cv in (("start", a), ("end", b)):
                if cv not in seen:
                    out.append(f"    1895 {where} {cv[0]}:{cv[1]} (words)  {_verse(A, cv, where)}")
                    seen.add(cv)
    for where, cv in (("start", s), ("end", e)):
        if cv not in seen:
            out.append(f"    1895 {where} {cv[0]}:{cv[1]} (served)  {_verse(A, cv, where)}")
    ranges = []
    for r in rows:
        if (r["kjv"], r["ne"]) not in ranges:
            ranges.append((r["kjv"], r["ne"]))
    for kj, ne in ranges:
        out += _target_lines(book, kj, "kjv")
        out += _target_lines(book, ne, "ne")
    return out


def write_sheet(rows: list[dict], path: str, only_open: bool = True) -> int:
    printed = align._printed_by_line()
    groups = defaultdict(list)
    for r in rows:
        groups[r["served"]].append(r)
    lines, n = [], 0
    for served, rs in groups.items():
        if only_open and all(r["check"] in ("auto", "decided") for r in rs):
            continue
        n += 1
        lines += entry(rs, printed) + [""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return n
