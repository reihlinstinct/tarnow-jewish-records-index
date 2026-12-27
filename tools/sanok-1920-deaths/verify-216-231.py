#!/usr/bin/env python3
"""Verify the assembled pages p216-p231 against the scope TSV and the source tables.

Checks, per page: front matter against the neutral scope TSV (unit, year, scan label, official
native URL, printed page for the side), the act sequence against the scope's running numbers,
exactly one of each field label per act, and that every value the page states for the
certificate, death, burial and residence lines is present in the source table it came from.
Nothing is normalized here; a mismatch is reported, never repaired.
"""
from pathlib import Path
import csv, re, sys

import os
W = Path(os.environ.get('SANOK_FIELDS_DIR', '/workspace/sanok-1920-fields'))
T = Path(os.environ.get('SANOK_WORK_DIR', '/tmp/sanok-1920-next'))
D = T / 'review-tree-216-231' / 'sanok' / '424' / 'acts' / 'deaths-1914'
PG = {'IV':'kwietnia','V':'maja','VI':'czerwca'}

def rows(p, header=True):
    with open(p, encoding='utf-8') as f:
        lines=[l.rstrip('\n') for l in f if l.strip() and not l.startswith('#')]
    if header: lines=lines[1:]
    return [l.split('\t') for l in lines]

scope = {r[0]: dict(zip(['scan_position','file_id','official_native_url','printed_left',
                         'printed_right','running_numbers','native_sha256'], r)) for r in rows(W/'Sanok-1920-s094-s101-neutral-scope-PRIVATE.tsv')}
c2 = {r[0]: r for r in rows(W/'c2-cert-094-101.tsv')}
join = {r[0]: r for r in rows(W/'join-094-101-detail.tsv')}
dates = {r[0]: r for r in rows(T/'dates-094-101.tsv')}
ort = {r[0]: r for r in rows(W/'ort-094-101.tsv')}

errs=[]
pages = sorted(D.glob('p*.md'), key=lambda p:int(p.stem[1:]))
if [int(p.stem[1:]) for p in pages] != list(range(216,232)):
    errs.append(f'page sequence {[p.stem for p in pages]}')

for p in pages:
    t = p.read_text(encoding='utf-8')
    _, fm, body = t.split('---\n', 2)
    md = dict(l.split(': ',1) for l in fm.strip().splitlines())
    scan = md['scan_label'].strip("'")
    s = scope[scan]
    if md['archive_unit'] != '60/424/0/-/10': errs.append(f'{p.name} unit')
    if md['year'] != '1920': errs.append(f'{p.name} year')
    if md['scan_url'] != s['official_native_url']: errs.append(f'{p.name} scan_url')
    want_page = int(s['printed_left'] if md['scan_side']=='L' else s['printed_right'])
    if int(md['page']) != want_page: errs.append(f'{p.name} page {md["page"]} != {want_page}')
    acts = [int(m) for m in re.findall(r'^### Akt (\d+)$', t, re.M)]
    want_acts = [int(x) for x in s['running_numbers'].split(',')]
    want_acts = want_acts[:2] if md['scan_side']=='L' else want_acts[2:]
    if acts != want_acts:
        errs.append(f'{p.name} acts {acts} != {want_acts}')
    for a in acts:
        a = str(a)
        blocks = re.split(r'^### Akt \d+$', t, flags=re.M)[1:]
        blk = blocks[acts.index(int(a))]
        for label in ('Poświadczenie','Zgon','Pogrzeb','Zmarły / Zmarła','Pochodzenie / miejsce zamieszkania'):
            if blk.count(f'**{label}:**') != 1: errs.append(f'{p.name} akt {a} label {label} count')
        cert = re.search(r'\*\*Poświadczenie:\*\* (.*)', blk).group(1)
        c = c2[a]
        for piece, src in ((c[3],'cert day'), (PG.get(c[4],c[4]),'cert month'), (c[6],'L number')):
            if piece not in cert: errs.append(f'{p.name} akt {a} {src} "{piece}" missing from cert line')
        death = re.search(r'\*\*Zgon:\*\* (.*)', blk).group(1)
        d = dates[a]
        for piece, src in ((d[4],'death day'), (PG.get(d[5],d[5]),'death month'), (d[6],'burial day in death? no')):
            if src == 'burial day in death? no': continue
            if piece not in death: errs.append(f'{p.name} akt {a} {src} "{piece}" missing from death line')
        bur = re.search(r'\*\*Pogrzeb:\*\* (.*)', blk).group(1)
        if d[6] not in bur: errs.append(f'{p.name} akt {a} burial day "{d[6]}" missing')
        if PG.get(d[7],d[7]) not in bur: errs.append(f'{p.name} akt {a} burial month missing')
        orig = re.search(r'\*\*Pochodzenie / miejsce zamieszkania:\*\* (.*)', blk).group(1)
        j = join[a]
        for piece, src in ((j[19],'wohnort'), (j[20].split(' (c5:')[0].strip(),'haus')):
            if piece != '[?]' and piece not in orig and not (piece.startswith('Sanoka') and 'Sanok' in orig):
                errs.append(f'{p.name} akt {a} {src} "{piece}" missing from origin line')

print('pages', len(pages), 'errors', len(errs))
for e in errs: print(' ', e)
sys.exit(1 if errs else 0)
