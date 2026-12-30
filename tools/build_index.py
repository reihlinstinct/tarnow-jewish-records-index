"""Generate the surname index and per-surname pages from the scan tables.

Reads tarnow/**/indexes/*/scan-*.md, writes surnames/index.md and
surnames/<slug>.md. Verbatim data only: spellings are not normalised,
variants stay separate, [?] uncertainty markers are carried through.
Stdlib only. Run before committing; CI fails if the output drifts.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

SCANLIST_BEGIN = '<!-- SCANLIST:BEGIN -->'
SCANLIST_END = '<!-- SCANLIST:END -->'


class ScanListError(RuntimeError):
    """Raised when index.md does not carry exactly one ordered scan-list marker pair."""

NUM = r'(?:\d+(?:\s*\[\?\])?|-)'
ROW = re.compile(r'^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(\d{4})\s*\|\s*(' + NUM + r')\s*\|\s*(' + NUM + r')\s*\|\s*$')
PAGE = re.compile(r'^## Page (\d+)')
UNCERTAIN = '[?]'


def frontmatter(text):
    if not text.startswith('---'):
        return {}
    end = text.find('\n---', 3)
    out = {}
    for line in text[3:end].splitlines():
        if ':' in line:
            key, _, value = line.partition(':')
            out[key.strip()] = value.strip()
    return out


def slugify(name):
    base = unicodedata.normalize('NFKD', name.lower())
    base = ''.join(c for c in base if not unicodedata.combining(c))
    slug = re.sub(r'[^a-z0-9]+', '-', base).strip('-')
    return slug or 'unknown'


def parse_scan(path):
    text = path.read_text(encoding='utf-8')
    meta = frontmatter(text)
    rows = []
    page = ''
    for line in text.splitlines():
        m = PAGE.match(line)
        if m:
            page = m.group(1)
            continue
        m = ROW.match(line)
        if not m:
            continue
        surname, given, year, karty, pozycyj = (g.strip() for g in m.groups())
        if surname.lower() == 'surname':
            continue
        uncertain = []
        if UNCERTAIN in surname:
            uncertain.append('surname')
        if UNCERTAIN in given:
            uncertain.append('given')
        if UNCERTAIN in karty:
            uncertain.append('karty')
        if UNCERTAIN in pozycyj:
            uncertain.append('pozycyj')
        surname = surname.replace(UNCERTAIN, '').strip()
        given = given.replace(UNCERTAIN, '').strip()
        karty = karty.replace(UNCERTAIN, '').strip()
        pozycyj = pozycyj.replace(UNCERTAIN, '').strip()
        rows.append({
            'surname': surname,
            'given': given,
            'year': year,
            'karty': karty,
            'pozycyj': pozycyj,
            'page': page,
            'scan': meta.get('scan', path.stem.replace('scan-', '')),
            'scan_url': meta.get('scan_url', ''),
            'scan_file': str(path),
            'uncertain': uncertain,
        })

    return rows


def numsort(value):
    """Sort key for act numbers; missing values ('-') sort first."""
    return -1 if value == '-' else int(value)


def guide_panel(root, lang='pl'):
    terms = json.loads((Path(root) / '_data' / 'table_terms.json').read_text(encoding='utf-8'))[lang]
    rows = ''.join(
        f'      <tr><td lang="{terms["code"]}">{t["source"]}</td><td lang="en">{t["en"]}</td><td lang="he" dir="rtl">{t["he"]}</td></tr>\n'
        for t in terms['terms'])
    return (
        '<section class="table-guide" aria-labelledby="table-guide-heading">\n'
        f'  <h2 id="table-guide-heading">About this table · <span lang="he" dir="rtl">על הטבלה</span> · <span lang="{terms["code"]}">{terms["source_name"]}</span></h2>\n'
        f'  <p lang="en">{terms["intro_en"]}</p>\n'
        f'  <p lang="he" dir="rtl">{terms["intro_he"]}</p>\n'
        '  <table>\n    <thead>\n      <tr>'
        f'<th scope="col" lang="{terms["code"]}">{terms["source_name"]}</th>'
        '<th scope="col" lang="en">English</th><th scope="col" lang="he" dir="rtl">עברית</th>'
        '</tr>\n    </thead>\n    <tbody>\n'
        + rows +
        '    </tbody>\n  </table>\n</section>\n')


def build(root):
    root = Path(root)
    scans = sorted(root.glob('tarnow/*/indexes/*/scan-*.md'),
                   key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', str(p))])
    rows = []
    for scan in scans:
        rel = str(scan.relative_to(root))
        for row in parse_scan(scan):
            row['scan_file'] = rel
            rows.append(row)
    by_surname = {}
    for row in rows:
        by_surname.setdefault(row['surname'], []).append(row)
    out_dir = root / 'surnames'
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob('*.md'):
        old.unlink()

    names = sorted(by_surname, key=str.casefold)
    slugs = {}
    used = set()
    for name in names:
        slug = slugify(name)
        n = 2
        while slug in used:
            slug = f'{slugify(name)}-{n}'
            n += 1
        used.add(slug)
        slugs[name] = slug

    for name in names:
        entries = sorted(by_surname[name],
                         key=lambda r: (r['year'], numsort(r['karty']), numsort(r['pozycyj'])))
        years = sorted({r['year'] for r in entries})
        lines = [
            '---',
            f'title: "{name} - Tarnow Jewish records index"',
            f'description: "Index entries for the surname {name} in the Jewish civil registry of Tarnow (Tarnow), Galicia: deaths index 1877-1899, with years, act numbers and scan links."',
            '---',
            '',
            f'# {name}',
            '',
            f'{len(entries)} index entr{"y" if len(entries) == 1 else "ies"}, deaths {years[0]}-{years[-1]}. '
            'Spelling as written in the index; check the [surname list](index) for variants. '
            'Act number = karty (register page) / pozycyj (act). [?] = uncertain reading.',
            '',
            '',
            guide_panel(root),
            '| Given name / note | Year | karty | pozycyj | Index page | Uncertain | Scan file | Original scan |',
            '|---|---|---|---|---|---|---|---|',
        ]
        for r in entries:
            scan_file = f"[scan {r['scan']}](../{r['scan_file'].replace('.md', '')})"
            original = f"[scan {r['scan']}]({r['scan_url']})" if r['scan_url'] else '-'
            unc = ' '.join(f'{field} {UNCERTAIN}' for field in r['uncertain'])
            lines.append(f"| {r['given']} | {r['year']} | {r['karty']} | {r['pozycyj']} | {r['page']} | {unc} | {scan_file} | {original} |")
        lines += ['', '[Back to the surname list](index)', '']
        (out_dir / f"{slugs[name]}.md").write_text('\n'.join(lines), encoding='utf-8')

    lines = [
        '---',
        'title: Surname index - Tarnow Jewish records index',
        'description: "Every surname in the transcribed Jewish civil registry indexes of Tarnow (Tarnow), Galicia: deaths index 1877-1899, with entry counts, years and links."',
        '---',
        '',
        '# Surname index',
        '',
        'Every surname spelling as written in the index. Variants of one name stay separate; search for variants. [?] = uncertain reading.',
        '',
        '| Surname | Entries | Years | Page |',
        '|---|---|---|---|',
    ]
    for name in names:
        entries = by_surname[name]
        years = sorted({r['year'] for r in entries})
        span = years[0] if len(years) == 1 else f'{years[0]}-{years[-1]}'
        mark = ' [?]' if any('surname' in r['uncertain'] for r in entries) else ''
        lines.append(f'| {name}{mark} | {len(entries)} | {span} | [{name}]({slugs[name]}) |')
    lines += ['', '[Back to the home page](../)', '']
    (out_dir / 'index.md').write_text('\n'.join(lines), encoding='utf-8')

    search = []
    for r in sorted(rows, key=lambda r: (r['surname'].casefold(), r['year'], numsort(r['karty']), numsort(r['pozycyj']))):
        entry = {'s': r['surname'], 'g': r['given'], 'y': r['year'], 'k': r['karty'],
                 'p': r['pozycyj'], 'n': r['scan'], 'u': f"surnames/{slugs[r['surname']]}",
                 'o': r['scan_url']}
        if r['uncertain']:
            entry['x'] = ' '.join(r['uncertain'])
        search.append(entry)
    (root / 'search-index.json').write_text(
        json.dumps(search, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')

    home = root / 'index.md'
    if not home.exists():
        # A missing home page used to skip the scan list silently: build()
        # returned success and index-fresh compared nothing, the same
        # green-pass-with-lost-home-page class as #314 and #377.
        raise ScanListError('index.md: file is missing, so the scan list cannot be checked')
    if home.exists():
        text = home.read_text(encoding='utf-8')
        begin, end = SCANLIST_BEGIN, SCANLIST_END
        # A missing marker used to leave index.md untouched, so the drift check
        # had nothing to compare and passed while the home page had lost its
        # scan links (#314, #377). Refuse to generate from an index.md whose
        # marker pair is not exactly one begin then one end.
        starts, ends = text.count(begin), text.count(end)
        if starts != 1 or ends != 1:
            raise ScanListError(
                f'index.md: expected exactly one {begin} and one {end}, '
                f'found {starts} start and {ends} end marker(s)')
        if text.index(end) < text.index(begin):
            raise ScanListError(f'index.md: {end} appears before {begin}')
        bullets = ['']
        for scan in scans:
            meta = frontmatter(scan.read_text(encoding='utf-8'))
            rel = str(scan.relative_to(root)).replace('.md', '')
            label = f"Scan {meta.get('scan', '?')}, pages {meta.get('pages', '?')}, {meta.get('letters', '?')}, {meta.get('years', '?')}"
            bullets.append(f'- [{label}]({rel})')
        bullets.append('')
        text = text[:text.index(begin) + len(begin)] + '\n'.join(bullets) + text[text.index(end):]
        home.write_text(text, encoding='utf-8')
    return len(names), len(rows)


def main(root='.'):
    try:
        names, rows = build(root)
    except ScanListError as exc:
        print(f'index.md scan list: {exc}', file=sys.stderr)
        return 1
    print(f'surname index: {names} surnames, {rows} entries')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
