"""Generate the surname index and per-surname pages from the scan tables.

Reads tarnow/**/indexes/*/scan-*.md, writes surnames/index.md and
surnames/<slug>.md. Verbatim data only: spellings are not normalised,
variants stay separate, [?] uncertainty markers are carried through.
Stdlib only. Run before committing; CI fails if the output drifts.
"""
import re
import sys
import unicodedata
from pathlib import Path

ROW = re.compile(r'^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(\d{4})\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*$')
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
        uncertain = UNCERTAIN in surname or UNCERTAIN in given
        surname = surname.replace(UNCERTAIN, '').strip()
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
                         key=lambda r: (r['year'], int(r['karty']), int(r['pozycyj'])))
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
            '| Given name / note | Year | karty | pozycyj | Index page | Uncertain | Scan file | Original scan |',
            '|---|---|---|---|---|---|---|---|',
        ]
        for r in entries:
            scan_file = f"[scan {r['scan']}](../{r['scan_file'].replace('.md', '')})"
            original = f"[scan {r['scan']}]({r['scan_url']})" if r['scan_url'] else '-'
            unc = UNCERTAIN if r['uncertain'] else ''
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
        mark = ' [?]' if any(r['uncertain'] for r in entries) else ''
        lines.append(f'| {name}{mark} | {len(entries)} | {span} | [{name}]({slugs[name]}) |')
    lines += ['', '[Back to the home page](../)', '']
    (out_dir / 'index.md').write_text('\n'.join(lines), encoding='utf-8')

    home = root / 'index.md'
    if home.exists():
        text = home.read_text(encoding='utf-8')
        begin, end = '<!-- SCANLIST:BEGIN -->', '<!-- SCANLIST:END -->'
        if begin in text and end in text:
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
    names, rows = build(root)
    print(f'surname index: {names} surnames, {rows} entries')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
