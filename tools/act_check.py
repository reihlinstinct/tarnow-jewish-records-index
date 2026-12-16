"""Structural consistency checks for act transcription pages (tarnow/*/acts/**/*.md).

The surname index (build_index.py) intentionally reads only the registry
index tables under indexes/*/scan-*.md, so the index-fresh CI job proves
nothing about act pages. This check closes that gap for the identity and
shape invariants every act page must keep:

1. frontmatter carries the source identity keys;
2. frontmatter act is N/YYYY and matches the act number in the file name
   (non-act pages such as covers and front/back matter are identified by an
   explicit 'none (...)' act value or a *-matter file name and are checked
   for identity keys only);
3. a "Nr aktu" table row exists whose leading number equals the act number;
4. every table row has at least two cells ('||' inside a cell is the
   sub-entry separator, not a column break).

English glosses in row cells are reported as advisories only: the legacy
books predate the no-gloss convention, and correcting them goes through the
source-review process, so they cannot gate CI yet.

Stdlib only. Exit 1 and print every structural violation on failure.
"""
import re
import subprocess
import sys
from pathlib import Path

REQUIRED_KEYS = ('archive', 'zespol', 'unit', 'book', 'scan', 'scan_url', 'unit_url', 'act')
IDENTITY_ONLY_KEYS = ('archive', 'zespol', 'unit', 'book')
SCAN_PAGE_KEYS = ('archive', 'zespol', 'unit', 'book', 'scan', 'scan_url', 'unit_url')
ACT_REF = re.compile(r'^(\d+)/(\d{4})$')
NON_ACT_ACT = re.compile(r'^(?:none |)\(')
PAREN_ACT_REF = re.compile(r'^(?:none )?\(\d+/\d{4}\)$')
HEADER = re.compile(r'^\|\s*(?:Rubryka|Column)\s*\|')
SEPARATOR = re.compile(r'^\|[\s:-]+\|')
SINGLE_PIPE = re.compile(r'(?<!\|)\|(?!\|)')
BANNED = re.compile(
    r'(?i)\b(?:died|stillborn|unnamed|without name|struck|overwritten|as written|'
    r'two surnames|two entries|margin note|margin:|above:|both marked|'
    r'surname written|check mark|checked|dto|unreadable|rewritten)\b'
)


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


def act_number_from_name(stem):
    m = re.search(r'(\d+)(?:-\d{4})?$', stem)
    return m.group(1) if m else None


def is_act_page(path, meta):
    """Act pages carry an N/YYYY act number. Everything else is a non-act
    page (cover, front/back matter, inserted sheet, scan metadata) and must
    show an explicit non-act signal so a malformed act value cannot slip
    through silently."""
    if ACT_REF.match(meta.get('act', '')):
        return True
    act_value = meta.get('act', '')
    if PAREN_ACT_REF.match(act_value):
        return None  # looks like a real act number in disguise; never downgrade silently
    if path.stem.endswith('-matter') or 'pages' in meta or NON_ACT_ACT.match(act_value):
        return False
    return None


def check_file(path, root):
    problems = []
    advisories = []
    text = path.read_text(encoding='utf-8')
    rel = path.relative_to(root)
    if text.startswith('---') and '\n---' not in text[3:]:
        problems.append(f'{rel}: frontmatter has no closing delimiter')
        return problems, advisories
    meta = frontmatter(text)
    act_page = is_act_page(path, meta)
    if act_page is None:
        problems.append(f'{rel}: cannot classify: act "{meta.get("act", "")}" is neither N/YYYY nor an explicit non-act marker')
        return problems, advisories
    if not act_page:
        keys = IDENTITY_ONLY_KEYS if path.stem.endswith('-matter') else SCAN_PAGE_KEYS
        for key in keys:
            if not meta.get(key):
                problems.append(f'{rel}: frontmatter missing {key}')
        return problems, advisories
    for key in REQUIRED_KEYS:
        if not meta.get(key):
            problems.append(f'{rel}: frontmatter missing {key}')
    ref = ACT_REF.match(meta.get('act', ''))
    if not ref:
        problems.append(f'{rel}: frontmatter act "{meta.get("act", "")}" is not N/YYYY or none (...)')
        return problems, advisories
    number = ref.group(1)
    name_number = act_number_from_name(path.stem)
    if name_number != number:
        problems.append(f'{rel}: file name act {name_number} != frontmatter act {number}')
    nr_aktu = None
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.startswith('|') or HEADER.match(line) or SEPARATOR.match(line):
            continue
        cells = [c.strip() for c in SINGLE_PIPE.split(line.strip().strip('|'))]
        if len(cells) < 2:
            problems.append(f'{rel}:{lineno}: table row has {len(cells)} cell(s), expected at least 2')
            continue
        if cells[0] == 'Nr aktu':
            nr_aktu = cells[1]
        if BANNED.search(cells[1]):
            advisories.append(f'{rel}:{lineno}: advisory: English gloss or annotation in row')
    if nr_aktu is None:
        problems.append(f'{rel}: no "Nr aktu" table row')
    else:
        row_number = re.match(r'^(\d+)', nr_aktu)
        if not row_number or row_number.group(1) != number:
            problems.append(f'{rel}: "Nr aktu" row "{nr_aktu}" does not match act {number}')
    return problems, advisories


def tracked_acts(root):
    out = subprocess.run(['git', 'ls-files', 'tarnow/*/acts/**/*.md'], cwd=root,
                         capture_output=True, text=True, check=False)
    files = [Path(root, p) for p in out.stdout.split('\n') if p]
    if not files:
        files = list(Path(root).glob('tarnow/*/acts/**/*.md'))
    return files


def main(root='.'):
    root = Path(root)
    bad = 0
    notes = 0
    for path in tracked_acts(root):
        problems, advisories = check_file(path, root)
        for problem in problems:
            print(problem)
            bad += 1
        for advisory in advisories:
            print(advisory)
            notes += 1
    print('act check:', 'FAILED' if bad else 'clean',
          f'({bad} structural findings, {notes} legacy gloss advisories)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
