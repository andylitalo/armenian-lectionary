"""Every scripture citation printed in the Տօնացոյց, read from the joined text.

A citation is an Armenian-numeral chapter and an Arabic verse after a book abbreviation
(«Ղուկ. Բ. 8»), usually followed by its incipit, «վ.» and the closing verse, then the
explicit (the reading's last words). The book is resolved from the last few words before
the chapter. Ported from the 2026-12-10 print pass (versification ledger §9).
"""
from __future__ import annotations

import re

from .text import NUMERALS, PrintText

NUM = NUMERALS
VAL = dict(zip('ԱԲԳԴԵԶԷԸԹ',range(1,10))); VAL.update(dict(zip('ԺԻԼԽԾԿՀՁՂ',range(10,100,10)))); VAL.update(dict(zip('ՃՄՅՆՇՈՉՊՋ',range(100,1000,100))))
def arm(s):
    t=0
    for ch in s:
        if ch not in VAL: return None
        t+=VAL[ch]
    return t
P = "St. Paul's Epistle to the %s"; PN = "St. Paul's %s Epistle to the %s"
ORDW = {'ա':1,'բ':2,'գ':3,'դ':4,'առաջին':1,'երկրորդ':2,'երրորդ':3,'չորրորդ':4}
ORDN = {1:'First',2:'Second',3:'Third',4:'Fourth'}
def resolve(words):
    """words: last few Armenian words before the anchor. Returns (book, note)."""
    lw = [w.lower() for w in words]
    ords = [ORDW[w.lower()] for w in words if w.lower() in ORDW]
    ordn = ords[-1] if ords else None
    j = ' '.join(lw)
    def has(*stems): return any(any(w.startswith(s) for w in lw) for s in stems)
    if has('կաթ'):
        if has('յովհ','յով'): return (f"St. John's {ORDN.get(ordn or 1)} Epistle General" if (ordn or 1)<3 else "St. John's Third Epistle"), None
        if has('պետ'): return f"St. Peter's {ORDN.get(ordn or 1)} Epistle General", None
        if has('յակ'): return "St. James General Epistle", None
        if has('յուդ'): return "St. Jude's General Epistle", None
        if ordn: return f"St. Peter's {ORDN[ordn]} Epistle General", 'Կաթ+ordinal read as Peter'
    if has('յակոբ') and not has('մարգարէ','եսայ'): return "St. James General Epistle", None
    if has('յուդիթ'): return 'Judith', None
    if has('յուդա'): return "St. Jude's General Epistle", None
    if has('պետ'): return f"St. Peter's {ORDN.get(ordn or 1)} Epistle General", None
    for stems, book in [(('յովհ',), 'John'), (('ղուկ',), 'Luke'), (('մատթ',), 'Matthew'), (('մարկ',), 'Mark'),
                        (('գործ',), 'Acts of the Apostles')]:
        if has(*stems): return book, None
    if has('կորն'): return PN % (ORDN[ordn or 0] if ordn else '?', 'Corinthians'), None if ordn else 'no ordinal'
    if has('թես'): return PN % (ORDN[ordn] if ordn else '?', 'Thessalonians'), None if ordn else 'no ordinal'
    if has('տիմ'): return ("St. Paul's %s Epistle to Timothy" % (ORDN[ordn] if ordn else '?')), None if ordn else 'no ordinal'
    for stems, name in [(('հռոմ','հռով'),'Romans'),(('եբր',),'Hebrews'),(('գաղ',),'Galatians'),(('եփես',),'Ephesians'),
                        (('փիլիպ',),'Philippians'),(('կողոս',),'Colossians')]:
        if has(*stems): return P % name, None
    if has('տիտ'): return "St. Paul's Epistle to Titus", None
    if has('բարուք'): return 'Baruch', None
    if has('ողբ'): return 'Lamentations', None
    if has('իմաս'): return 'Wisdom', None
    if has('ժողով'): return 'Ecclesiastes', None
    if has('օրի'): return 'Deuteronomy', None
    if has('թագ'):
        return ({1:'1 Samuel',2:'2 Samuel',3:'1 Kings',4:'2 Kings'}.get(ordn,'? Kingdoms')), None if ordn else 'no ordinal'
    if has('մնաց'): return f"{ordn or '?'} Chronicles", None
    if has('մակաբ'): return f"{ordn or '?'} Maccabees", None
    for stems, book in [(('եսայ',),'Isaiah'),(('երեմ',),'Jeremiah'),(('եզեկ','եղեկ'),'Ezekiel'),(('դան',),'Daniel'),
        (('ովսէ',),'Hosea'),(('յովէլ','յովել'),'Joel'),(('ամովս',),'Amos'),(('միքիա',),'Micah'),(('նաւում',),'Nahum'),
        (('սոփոն',),'Zephaniah'),(('զաք',),'Zechariah'),(('մաղաք',),'Malachi'),(('յովնան',),'Jonah'),(('աբդիու',),'Obadiah'),
        (('ամբակ',),'Habakkuk'),(('անգէ',),'Haggai'),(('առակ',),'Proverbs'),(('յոբ','յովբ'),'Job'),(('երգ',),'Song of Solomon'),
        (('ծնն',),'Genesis'),(('ելից',),'Exodus'),(('ղեւտ',),'Leviticus'),(('թուոց',),'Numbers'),(('յեսու',),'Joshua'),
        (('եսթեր',),'Esther')]:
        if has(*stems): return book, None
    return None, 'unresolved book'
A = re.compile(rf'(?<![Ա-Ֆա-ֆ])([{NUM}]{{1,3}})\s*\.?\s*(\d{{1,3}})(?=\s*\.?\s*[Ա-Ֆա-ֆ«(])')
VE = re.compile(rf'(?<![Ա-Ֆա-ֆ])(?:վ|վերջ)\s*\.?\s*(?:([{NUM}]{{1,3}})\s*\.?\s*)?(\d{{1,3}})')
def extract(pt: PrintText) -> list[dict]:
    """Every citation printed in the text, in book order."""
    text = pt.text
    out = []
    def is_vend(m):
        pre = re.findall(r'[Ա-Ֆա-ֆև]+', re.split(r'[։:]', text[max(0,m.start()-40):m.start()])[-1])
        return bool(pre) and pre[-1] == 'վ'
    anchors = [m for m in A.finditer(text) if not is_vend(m)]
    for i, m in enumerate(anchors):
        pre = text[max(0,m.start()-40):m.start()]
        pre = re.split(r'[։:]', pre)[-1]
        words = re.findall(r'[Ա-Ֆա-ֆև]+', pre)[-4:]
        if words and words[-1] == 'վ': continue          # a cross-chapter verse end
        book, note = resolve(words)
        if book is None: continue
        nxt = anchors[i+1].start() if i+1 < len(anchors) else len(text)
        seg = text[m.end(): min(nxt, m.end()+260)]
        ve = VE.search(seg)
        stop = seg.find('։')
        if ve and stop != -1 and ve.start() > stop: ve = None
        rec = dict(line=pt.line_at(m.start()), book=book, book_raw=' '.join(words),
                   ch=arm(m.group(1)), v1=int(m.group(2)), note=note)
        if ve:
            rec['ch2'] = arm(ve.group(1)) if ve.group(1) else rec['ch']
            rec['v2'] = int(ve.group(2))
            rec['incipit'] = re.sub(r'\s+',' ',seg[:ve.start()]).strip(' .')
            tail = seg[ve.end():]
            e = re.split(r'[։]', tail)[0]
            rec['explicit'] = re.sub(r'\s+',' ',e).strip(' .')
        else:
            rec['ch2'] = rec['ch']; rec['v2'] = None
            rec['incipit'] = re.sub(r'\s+',' ',re.split('[։]',seg)[0]).strip(' .')
            rec['explicit'] = ''
        c2 = '' if rec['ch2']==rec['ch'] else f"{rec['ch2']}."
        rec['cite'] = f"{book} {rec['ch']}.{rec['v1']}" + (f"-{c2}{rec['v2']}" if rec['v2'] is not None else '')
        out.append(rec)
    return out
