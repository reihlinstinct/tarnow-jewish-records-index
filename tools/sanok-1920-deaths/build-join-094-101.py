#!/usr/bin/env python3
"""Build join-094-101-detail.tsv (23 columns, same shape as join-090-093-detail.tsv).

Sources, all read as-is; no field is invented and [?] is never normalized:
  c2-cert-094-101.tsv        cert_day, cert_month (the Poświadczenie line)
  /tmp/sanok-1920-next/dates-094-101.tsv   death_day, burial_day, day_status
  fields-094-101.tsv         sex, age word/numeral, stan bands, cause, c10, confidence, note
  /tmp/sanok-1920-next/c5-name-094-101.tsv name_read, flags, name_confidence
  places-094-101.tsv         wohnort (c5 Miejsce zamieszkania)
  house-094-101.tsv          haus_nr = its resolved column (the c3/c5 reconciliation)
  ort-094-101.tsv            ort_c3 (c3 Miejsce i Nr domu), ort_c4 (c4 burial place)
"""
from pathlib import Path

import os
W = Path(os.environ.get('SANOK_FIELDS_DIR', '/workspace/sanok-1920-fields'))
T = Path(os.environ.get('SANOK_WORK_DIR', '/tmp/sanok-1920-next'))

def rows(p, header=False):
    with open(p, encoding='utf-8') as f:
        lines = [l.rstrip('\n') for l in f if l.strip() and not l.startswith('#')]
    if header:
        lines = lines[1:]
    return [l.split('\t') for l in lines]

c2 = {r[0]: r for r in rows(W / 'c2-cert-094-101.tsv', header=True)}
dates = {r[0]: r for r in rows(T / 'dates-094-101.tsv', header=True)}
fields = {r[0]: r for r in rows(W / 'fields-094-101.tsv')}
names = {r[0]: r for r in rows(T / 'c5-name-094-101.tsv', header=True)}
places = {r[0]: r for r in rows(W / 'places-094-101.tsv', header=True)}
house = {r[0]: r for r in rows(W / 'house-094-101.tsv', header=True)}
ort = {r[0]: r for r in rows(W / 'ort-094-101.tsv', header=True)}

MONTH = {'IV': 'kwiecien', 'V': 'maj', 'VI': 'czerwiec'}
# act 85: the dates layer carries burial day [4/5?] against a death day of 14, and a burial
# cannot precede the death it follows. The cell is not re-read yet, so the join publishes [?]
# rather than an impossible number; the dates layer itself is left as recorded.
BURIAL_OVERRIDE = {'85': '[?]'}
STAN = {0: 'wolny', 1: 'zonaty', 2: 'wdowiec'}

def stan_status(bands):
    b = [x.strip() for x in bands]
    if len(b) == 3 and b.count('K') == 1:
        return STAN[b.index('K')]
    return '[?]'

cols = ['act','scan','cert_day','month','death_day','burial_day','day_status','age_word',
        'age_numeral','age_effective','age_status','sex','sex_evidence','status',
        'status_evidence','name_read','flags','name_confidence','c10','wohnort','haus_nr',
        'ort_c3','ort_c4']

out = [cols]
for act in [str(a) for a in range(81, 113)]:
    f = fields[act]
    d = dates[act]
    c = c2[act]
    p = places[act]
    h = house[act]
    o = ort[act]
    n = names[act]
    age_cell = f[4]
    num = '[?]'
    if '(:' in age_cell:
        num = age_cell[age_cell.index('(:'):].strip()
    elif '(:' in f[5]:
        num = f[5].strip()
    bands = [f[6], f[7], f[8]]
    out.append([
        act, f[1],
        c[3], MONTH.get(c[4], c[4]),
        d[4], BURIAL_OVERRIDE.get(act, d[6]),
        d[10],
        age_cell, num, num, f[11],
        f[3], f[12],
        stan_status(bands), 'bands ' + '/'.join(bands),
        n[2], n[4], n[3], f[10],
        p[2], (h[5] if not (h[5] == '[?]' and p[3] not in ('[?]', '')) else f'[?] (c5: {p[3]})'),
        o[2], o[4],
    ])

with open(W / 'join-094-101-detail.tsv', 'w', encoding='utf-8') as fh:
    for r in out:
        fh.write('\t'.join(r) + '\n')
print('rows', len(out) - 1, 'cols', len(cols))
