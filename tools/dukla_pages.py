"""Validation and page discovery for Dukla death-register scan pages.

The two original numbering layers stay in their own tables. Never turn a
Dukla value into a Tarnów karty/pozycyj, or index personal fields implicitly.
"""
import re
import subprocess
from pathlib import Path

PATTERNS = ('dukla/*/acts/deaths-*/*.md', 'dukla/*/indexes/deaths-*/*.md')
PATH = re.compile(r'dukla/[0-9]+/(acts|indexes)/deaths-([0-9]{4})/(index|scan-[0-9]+[lr]?)\.md')
SCAN_FILENAME = re.compile(r'scan-([0-9]+)([lr]?)')
KEYS = ('archive', 'zespol', 'sygnatura', 'unit', 'kind', 'year', 'unit_url')
SCAN = re.compile(r'[1-9][0-9]*')
SOURCE = re.compile(r'https://photos\.szukajwarchiwach\.gov\.pl/[a-zA-Z0-9_-]+')
UNIT = re.compile(r'https://www\.szukajwarchiwach\.gov\.pl/(?:[a-z]{2}/)?jednostka/-/jednostka/([0-9]+)')


def discover(root):
    root = Path(root)
    tracked = subprocess.run(['git', 'ls-files', '-z', '--', *(f':(glob){p}' for p in PATTERNS)],
                             cwd=root, capture_output=True, text=True, check=False)
    files = (map(Path, filter(None, tracked.stdout.split('\0'))) if tracked.returncode == 0
             else (p.relative_to(root) for pattern in PATTERNS for p in root.glob(pattern)))
    return sorted(root / p for p in files)


def frontmatter(text):
    """Read our strict metadata shape, including the YAML pages sequence."""
    lines = text.splitlines()
    if not lines or lines[0] != '---':
        return {}
    meta = {}
    active = None
    for line in lines[1:]:
        if line == '---':
            return meta
        if not line.strip():
            continue
        item = re.fullmatch(r' *- ([1-9][0-9]*)', line)
        if active == 'pages' and item and isinstance(meta[active], list):
            meta[active].append(int(item[1]))
            continue
        pair = re.fullmatch(r'([a-z_]+): *(.*)', line)
        if not pair or pair[1] in meta:
            return {}
        active, value = pair.groups()
        meta[active] = [] if active == 'pages' and not value else value
    return {}


def check_page(path, root, text, meta):
    rel = path.relative_to(root)
    match = PATH.fullmatch(rel.as_posix())
    if not match:
        return [f'{rel}: unsupported Dukla death page path']
    section, year, stem = match.groups()
    required = KEYS if stem == 'index' else KEYS + ('scan', 'scan_url', 'pages')
    if any(not meta.get(key) for key in required):
        return [f'{rel}: Dukla metadata missing {key}' for key in required if not meta.get(key)]
    errors = []
    unit = UNIT.fullmatch(meta['unit_url'])
    if not unit or unit[1] != meta['unit']:
        errors.append(f'{rel}: Dukla matching catalogue unit link required')
    if meta['year'] != year:
        errors.append(f'{rel}: Dukla metadata year must agree with the path')
    if stem == 'index':
        if meta['kind'] != 'overview':
            errors.append(f'{rel}: Dukla index.md must be an overview')
    else:
        pages = meta['pages']
        if not isinstance(pages, list) or len(pages) not in (1, 2) or pages != list(range(pages[0], pages[0] + len(pages))):
            errors.append(f'{rel}: Dukla scan needs one or two consecutive physical pages')
        scan = meta['scan']
        match = SCAN_FILENAME.fullmatch(stem)
        side = meta.get('side', '')
        if (not SCAN.fullmatch(scan) or scan != match[1].lstrip('0')
                or side not in ('', 'L', 'R') or (match[2] and side != match[2].upper())):
            errors.append(f'{rel}: Dukla scan and side must agree with the scan filename')
        kinds = ('register', 'title', 'boundary') if section == 'acts' else ('index', 'boundary')
        if meta['kind'] not in kinds:
            errors.append(f'{rel}: Dukla page kind must agree with acts/indexes path')
        if not SOURCE.fullmatch(meta['scan_url']):
            errors.append(f'{rel}: Dukla archive scan link required')
    width = None
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith('|'):
            width = None
            continue
        if not line.rstrip().endswith('|'):
            errors.append(f'{rel}:{number}: Dukla table row missing final pipe')
            continue
        cells = re.split(r'(?<!\\)\|', line.strip())[1:-1]
        if width is None:
            width = len(cells)
        if width < 2 or len(cells) != width:
            errors.append(f'{rel}:{number}: Dukla table row disagrees with its header width')
    return errors
