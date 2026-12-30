"""Structural consistency checks for act transcription pages (tarnow/*/acts/**/*.md).

The surname index (build_index.py) intentionally reads only the registry
index tables under indexes/*/scan-*.md, so the index-fresh CI job proves
nothing about act pages. This check closes that gap for the identity and
shape invariants every act page must keep:

1. frontmatter carries the source identity keys;
2. frontmatter act is N/YYYY (optionally paired-quoted) and matches the act number in the file name
   (N./YYYY additionally requires the same literal dot in the rubric and
   the numeric act-N-YYYY file name)
   (except for a scan-qualified retrospective entry with an uncertain prefix
   or an inserted card with an uncertain whole number)
   (non-act pages such as covers and front/back matter are identified by an
   explicit 'none (...)' act value or a *-matter file name and are checked
   for identity keys only);
3. every "Nr aktu" table row preserves the act number and matching year, if given;
   the /29 marriage form may use its literal bilingual number label;
   an unnumbered /29 entry preserves the source glyph and uses a matching
   scan, row, and year locator as its identity, never a serial number;
   the documented unnumbered /51 and /52 death acts use exact source locators;
   a single source-written trailing dot is allowed;
   for an ordinary act, one struck numeric preface may precede the active act number;
   for a retrospective act with an uncertain prefix and readable digits,
   the scan-qualified file name, frontmatter and rubric must agree;
4. every table row has at least two cells ('||' inside a cell is the
   sub-entry separator, not a column break) and ends with its closing pipe,
   so a row cannot run on into the next line unnoticed;
5. an act identity has only one canonical file per unit; a duplicate
   printed act number can have multiple labelled tables in that file.
   The documented /40 pair of literal 39s uses distinct scan-row identities.

English glosses in row cells are reported as advisories only: the legacy
books predate the no-gloss convention, and correcting them goes through the
source-review process, so they cannot gate CI yet.

Stdlib only. Exit 1 and print every structural violation on failure.
"""
import re
import subprocess
import sys
from unicodedata import decimal
from pathlib import Path

import dukla_pages

REQUIRED_KEYS = ('archive', 'zespol', 'unit', 'book', 'scan', 'scan_url', 'unit_url', 'act')
IDENTITY_ONLY_KEYS = ('archive', 'zespol', 'unit', 'book')
SCAN_PAGE_KEYS = ('archive', 'zespol', 'unit', 'book', 'scan', 'scan_url', 'unit_url')
ACT_REF = re.compile(r'^(\d+)/(\d{4})$')
STRUCK_ACT_PREFIX = re.compile(r'^~~(\d+)~~[ \t]+')
DOTTED_ACT_REF = re.compile(r'^(\d+)\./(\d{4})$')
DOTTED_ACT_ROW_REF = re.compile(r'^(\d+)\.(?=\s*(?:\[|$))')
INSERT_ACT_REF = re.compile(r'^(\d+ \[\?\])/(\d{4})$')
INSERT_NAME = re.compile(r'^act-wkladka-s(\d{3})-(\d{4})$')
INSERT_ROW_REF = re.compile(r'^(\d+ \[\?\])(?:/(\d{4}))?(?=\s*(?:\[|$))')
UNCERTAIN_ACT_REF = re.compile(r'^(\[\?\]\d+)/(\d{4})$')
RETROSPECTIVE_NAME = re.compile(r'^act-retrospektywny-s(\d{3})-(\d{4})$')
ACT_ROW_REF = re.compile(r'^(\d+)(?:/(\d{4}))?\.?(?=\s*(?:\[|$))')
MARRIAGE_29_DIR = ('tarnow', '55222', 'acts', 'marriages-1877-1892')
MARRIAGE_29_NUMBER_LABEL = '1. Liczba porządkowa / Fortlaufende Zahl'
UNNUMBERED_29_NAME = re.compile(r'^act-s(\d{3})-r([1-9]\d*)-(\d{4})$')
UNNUMBERED_29_REF = re.compile(r'^bez numeru \((\d{4}), skan ([1-9]\d*), wiersz ([1-9]\d*)\)$')
UNNUMBERED_29_GLYPH = '[przekreślona pętla]'
DEATH_51_DIR = ('tarnow', '55222', 'acts', 'deaths-1880-1887')
DEATH_51_UNIT = '5832198'
DEATH_51_SHELF = '33/276/0/-/51'
# Independently verified /51 rows whose number cells contain a nonnumeric
# crossed loop. Do not infer their serial from neighboring numbered acts.
# Each entry pins the identity, corrected manuscript pages and catalogue scan.
DEATH_51_UNNUMBERED_LOCATORS = {
    'act-s136-r5-1883.md': (('1883', '136', '5'), '266-267',
                           'https://photos.szukajwarchiwach.gov.pl/764f756dab928a0430b75bc646534004ab292d2959410046988c587ce5f9f5cb_max'),
    'act-s154-r6-1883.md': (('1883', '154', '6'), '302-303',
                           'https://photos.szukajwarchiwach.gov.pl/bce0b93d1d5f054be42a98be749d108957db3cbf2a30ece83d435e9a6badd70a_max'),
    'act-s159-r1-1883.md': (('1883', '159', '1'), '312-313',
                           'https://photos.szukajwarchiwach.gov.pl/68cfe4d1f32cf80864e539be2db70f530f94f700133ea786e70b8a24b921dfc4_max'),
    'act-s167-r5-1883.md': (('1883', '167', '5'), '328-329',
                           'https://photos.szukajwarchiwach.gov.pl/f6b65be0680ff64a3c629f2a1d282aeab75a50f56fe384c60c5ff9019a0a27f5_max'),
}
DEATH_51_UNNUMBERED_GLYPH = '[przekreślona pętla]'

DEATH_52_DIR = ('tarnow', '55222', 'acts', 'deaths-1887-1895')
DEATH_52_UNIT = '5832199'
DEATH_52_SHELF = '33/276/0/-/52'
# Independently verified physical bands. None has a numeric serial.
DEATH_52_UNNUMBERED_LOCATORS = {
    'act-s035-r2-1888.md': (('1888', '35', '2'), '64-65',
                           'https://photos.szukajwarchiwach.gov.pl/43602edede38071ca0da637be72ea71f279fa98f39f37563a2c453322a4f719e_max'),
    'act-s039-r4-1888.md': (('1888', '39', '4'), '72-73',
                           'https://photos.szukajwarchiwach.gov.pl/ccaadcb24672a124fd64f7384cef8e8e9f70ea006bf451bece04f06bfc602f3d_max'),
    'act-s134-r2-1890.md': (('1890', '134', '2'), '262-263',
                           'https://photos.szukajwarchiwach.gov.pl/561e11894c935b939b4b1ccebadc313d27ac7216cb48f87403b5c91b89d83b11_max'),
    'act-s157-r1-1890.md': (('1890', '157', '1'), '308-309',
                           'https://photos.szukajwarchiwach.gov.pl/e3721e572e6c6cc10543a5579279cdc304ee36224d264ba6494dc880377ef05b_max'),
}
DEATH_52_UNNUMBERED_GLYPH = '⊖'

MARRIAGE_40_DIR = ('tarnow', '55222', 'acts', 'marriages-1907')
MARRIAGE_40_UNIT = '5832186'
MARRIAGE_40_SHELF = '33/276/0/-/40'
# Scan 17, manuscript pp. 28–29: original rows 2 and 3 both read 39.
# Neither row may be published under a bare 39 or an inferred 38 identity.
MARRIAGE_40_DUPLICATE_LOCATORS = {'act-s017-r2-1907.md': '17:2',
                                  'act-s017-r3-1907.md': '17:3'}
UNCERTAIN_ROW_REF = re.compile(r'^(\[\?\]\d+)(?:/(\d{4}))?(?=\s*(?:\[|$))')
NON_ACT_ACT = re.compile(r'^(?:none )?\([^\n]+\)$')
PAREN_HAS_ACT_REF = re.compile(r'\d+(?:\.| \[\?\])?/\d{4}')
HEADER = re.compile(r'^\|\s*(?:Rubryka|Column)\s*\|')
SEPARATOR = re.compile(r'^\|[\s:-]+\|')
SINGLE_PIPE = re.compile(r'(?<!\|)\|(?!\|)')
BANNED = re.compile(
    r'(?i)\b(?:died|stillborn|unnamed|without name|struck|overwritten|as written|'
    r'two surnames|two entries|margin note|margin:|above:|both marked|'
    r'surname written|check mark|checked|dto|unreadable|rewritten)\b'
)


def frontmatter(text):
    """Parse the YAML-style front matter. The closing delimiter is the first
    line that is exactly '---'; every line before it must be blank or a
    key: value pair, so a rule line later in the body cannot close it."""
    if not text.startswith('---'):
        return {}
    out = {}
    for line in text.splitlines()[1:]:
        if line.strip() == '---':
            return out
        if not line.strip():
            continue
        if ':' not in line:
            if line[0] in ' \t':
                continue  # folded-scalar continuation line
            return {}
        key, _, value = line.partition(':')
        out[key.strip()] = value.strip()
    return None


def act_number_from_name(stem):
    m = re.search(r'(\d+)(?:-\d{4})?$', stem)
    return m.group(1) if m else None


def quoted_scalar(value):
    # Unwrap only one pair of matching, outer YAML scalar quotes.
    if len(value) >= 2 and value[0] in ('"', "'") and value[-1] == value[0]:
        return value[1:-1]
    return None


def ordinary_act_ref(value):
    scalar = quoted_scalar(value)
    return ACT_REF.fullmatch(scalar if scalar is not None else value)


def uncertain_act_ref(value):
    # The uncertainty marker starts with a YAML flow delimiter, so the
    # scalar must be quoted in frontmatter.
    scalar = quoted_scalar(value)
    return UNCERTAIN_ACT_REF.fullmatch(scalar) if scalar is not None else None


def inserted_act_ref(value):
    scalar = quoted_scalar(value)
    return INSERT_ACT_REF.fullmatch(scalar) if scalar is not None else None


def unnumbered_29_ref(value):
    scalar = quoted_scalar(value)
    return UNNUMBERED_29_REF.fullmatch(scalar if scalar is not None else value)


def is_marriage_29(rel, meta):
    return (rel.parts[:-1] == MARRIAGE_29_DIR and meta.get('unit') == '5832173'
            and meta.get('sygnatura') == '33/276/0/-/29')


def is_death_51(rel, meta):
    return (rel.parts[:-1] == DEATH_51_DIR and meta.get('unit') == DEATH_51_UNIT
            and meta.get('sygnatura') == DEATH_51_SHELF)


def is_death_52(rel, meta):
    return (rel.parts[:-1] == DEATH_52_DIR and meta.get('unit') == DEATH_52_UNIT
            and meta.get('sygnatura') == DEATH_52_SHELF)


def decimal_identity(value):
    """Compare decimal identities without changing their source spelling."""
    return ''.join(str(decimal(digit)) for digit in value)


def marriage_40_duplicate_locator(rel, meta):
    ref = ordinary_act_ref(meta.get('act', ''))
    if (rel.parts[:-1] == MARRIAGE_40_DIR
            and meta.get('unit') == MARRIAGE_40_UNIT
            and meta.get('sygnatura') == MARRIAGE_40_SHELF
            and meta.get('scan') == '17'
            and ref and ref.groups() == ('39', '1907')):
        return MARRIAGE_40_DUPLICATE_LOCATORS.get(rel.name)
    return None


def matching_scan_name(match, scan, year):
    return (match and re.fullmatch(r'[1-9]\d*', scan)
            and match.group(1) == scan.zfill(3) and match.group(2) == year)


def is_act_page(path, meta, *, scan_row_name=None):
    """Return True for an act, False for explicit non-act metadata, or None
    for malformed data. Non-act signals cannot mask a malformed act value."""
    act_value = meta.get('act', '')
    if scan_row_name or unnumbered_29_ref(act_value):
        return True
    if uncertain_act_ref(act_value) or inserted_act_ref(act_value):
        return True
    if RETROSPECTIVE_NAME.fullmatch(path.stem) or INSERT_NAME.fullmatch(path.stem):
        return None
    if ordinary_act_ref(act_value) or DOTTED_ACT_REF.fullmatch(act_value):
        return True
    if NON_ACT_ACT.fullmatch(act_value) and not PAREN_HAS_ACT_REF.search(act_value):
        return False
    if act_value in ('', 'none') and (path.stem.endswith('-matter') or 'pages' in meta):
        return False
    return None


def check_file(path, root):
    problems = []
    advisories = []
    text = path.read_text(encoding='utf-8')
    rel = path.relative_to(root)
    meta = frontmatter(text)
    if meta is None or (text.startswith('---') and not meta and '\n---\n' not in text[:4]):
        problems.append(f'{rel}: frontmatter has no closing delimiter')
        return problems, advisories
    marriage_29 = is_marriage_29(rel, meta)
    locator_51 = DEATH_51_UNNUMBERED_LOCATORS.get(rel.name) if rel.parts[:-1] == DEATH_51_DIR else None
    locator_52 = DEATH_52_UNNUMBERED_LOCATORS.get(rel.name) if rel.parts[:-1] == DEATH_52_DIR else None
    scan_row_name = UNNUMBERED_29_NAME.fullmatch(path.stem) if marriage_29 or locator_51 or locator_52 else None
    act_page = is_act_page(path, meta, scan_row_name=scan_row_name)
    if act_page is None:
        problems.append(f'{rel}: cannot classify: act "{meta.get("act", "")}" is neither N/YYYY, N./YYYY, a quoted uncertain retrospective or inserted-card act, nor an explicit non-act marker')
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
    value = meta.get('act', '')
    duplicate_locator = marriage_40_duplicate_locator(rel, meta)
    if rel.parts[:-1] == MARRIAGE_40_DIR and not duplicate_locator:
        numeric = ordinary_act_ref(value) or DOTTED_ACT_REF.fullmatch(value)
        if numeric and not all(part.isascii() for part in numeric.groups()):
            problems.append(f'{rel}: /40 numeric act identities require ASCII digits')
        elif UNNUMBERED_29_NAME.fullmatch(path.stem) or (numeric and numeric.group(2) == '1907'
                                                         and numeric.group(1).lstrip('0') == '39'):
            problems.append(f'{rel}: /40 act 39 requires one of the two documented scan-row identities')
    uncertain = uncertain_act_ref(value)
    inserted = inserted_act_ref(value)
    dotted = DOTTED_ACT_REF.fullmatch(value)
    unnumbered = unnumbered_29_ref(value)
    if locator_51 or locator_52:
        identity, pages, scan_url = locator_51 or locator_52
        register = '/51' if locator_51 else '/52'
        matches_register = is_death_51(rel, meta) if locator_51 else is_death_52(rel, meta)
        if (not matches_register or not unnumbered or unnumbered.groups() != identity
                or meta.get('scan') != identity[1] or meta.get('pages') != pages
                or meta.get('scan_url') != scan_url):
            problems.append(f'{rel}: {register} unnumbered death act requires the documented scan, row, year, pages and source scan')
            return problems, advisories
    elif unnumbered or scan_row_name:
        if not marriage_29 or not unnumbered or not scan_row_name:
            problems.append(f'{rel}: unnumbered act requires a documented register and matching scan-row identity')
            return problems, advisories
        year, scan, row = unnumbered.groups()
        if scan_row_name.groups() != (scan.zfill(3), row, year) or meta.get('scan') != scan:
            problems.append(f'{rel}: unnumbered act requires agreement on scan, row and year')
    else:
        ref = uncertain or inserted or dotted or ordinary_act_ref(value)
        number, year = ref.groups()
    if unnumbered or duplicate_locator:
        pass  # The file's scan-row locator is distinct from the written serial.
    elif uncertain:
        if not matching_scan_name(RETROSPECTIVE_NAME.fullmatch(path.stem), meta.get('scan', ''), year):
            problems.append(f'{rel}: uncertain retrospective act requires a matching scan-qualified file name and year')
    elif inserted:
        if not matching_scan_name(INSERT_NAME.fullmatch(path.stem), meta.get('scan', ''), year):
            problems.append(f'{rel}: uncertain inserted-card act requires a matching scan-qualified file name and year')
    elif dotted:
        if path.stem != f'act-{number}-{year}':
            problems.append(f'{rel}: dotted frontmatter act requires the matching numeric act-{number}-{year} file name')
    else:
        name_number = act_number_from_name(path.stem)
        if name_number != number:
            problems.append(f'{rel}: file name act {name_number} != frontmatter act {number}')
    act_rows = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.startswith('|') or HEADER.match(line) or SEPARATOR.match(line):
            continue
        if not line.rstrip().endswith('|'):
            problems.append(f'{rel}:{lineno}: table row has no closing pipe')
        cells = [c.strip() for c in SINGLE_PIPE.split(line.strip().strip('|'))]
        if len(cells) < 2:
            problems.append(f'{rel}:{lineno}: table row has {len(cells)} cell(s), expected at least 2')
            continue
        if cells[0] == 'Nr aktu' or (marriage_29 and cells[0] == MARRIAGE_29_NUMBER_LABEL):
            act_rows.append((lineno, cells[0], cells[1]))
        if BANNED.search(cells[1]):
            advisories.append(f'{rel}:{lineno}: advisory: English gloss or annotation in row')
    if unnumbered:
        if locator_51:
            register, expected = '/51', ('Nr aktu', DEATH_51_UNNUMBERED_GLYPH)
        elif locator_52:
            register, expected = '/52', ('Nr aktu', DEATH_52_UNNUMBERED_GLYPH)
        else:
            register, expected = '/29', (MARRIAGE_29_NUMBER_LABEL, UNNUMBERED_29_GLYPH)
        if len(act_rows) != 1 or act_rows[0][1:] != expected:
            problems.append(f'{rel}: unnumbered act needs one literal {register} glyph row and no serial number')
        return problems, advisories
    if duplicate_locator:
        if len(act_rows) != 1 or act_rows[0][1:] != ('Nr aktu', '39'):
            problems.append(f'{rel}: /40 scan-row identity requires exactly one literal 39 rubric')
        return problems, advisories
    if not act_rows:
        label = f'"Nr aktu" or "{MARRIAGE_29_NUMBER_LABEL}"' if marriage_29 else '"Nr aktu"'
        problems.append(f'{rel}: no {label} table row')
    row_pattern = (UNCERTAIN_ROW_REF if uncertain else INSERT_ROW_REF if inserted
                   else DOTTED_ACT_ROW_REF if dotted else ACT_ROW_REF)
    for lineno, label, nr_aktu in act_rows:
        active_value = nr_aktu
        if not uncertain and not inserted and not dotted:
            struck = STRUCK_ACT_PREFIX.match(nr_aktu)
            if struck and struck.group(1) != number:
                active_value = nr_aktu[struck.end():]
        row_ref = row_pattern.match(active_value)
        row_year = row_ref.group(2) if row_ref and not dotted else None
        if not row_ref or row_ref.group(1) != number or row_year not in (None, year):
            problems.append(f'{rel}:{lineno}: "{label}" row "{nr_aktu}" does not match act {number}/{year}')
    return problems, advisories


def tracked_acts(root):
    out = subprocess.run(['git', 'ls-files', 'tarnow/*/acts/**/*.md'], cwd=root,
                         capture_output=True, text=True, check=False)
    files = [Path(root, p) for p in out.stdout.split('\n') if p]
    if not files:
        files = list(Path(root).glob('tarnow/*/acts/**/*.md'))
    return files


def duplicate_act_findings(files, root):
    seen = {}
    for path in sorted(set(files)):
        meta = frontmatter(path.read_text(encoding='utf-8')) or {}
        raw_unit = meta.get('unit', '')
        unit = quoted_scalar(raw_unit) or raw_unit
        value = meta.get('act', '')
        rel = path.relative_to(root)
        death_locators = (DEATH_51_UNNUMBERED_LOCATORS if is_death_51(rel, meta) else
                          DEATH_52_UNNUMBERED_LOCATORS if is_death_52(rel, meta) else None)
        unnumbered = unnumbered_29_ref(value) if is_marriage_29(rel, meta) or death_locators else None
        if (death_locators and unnumbered
                and not any(unnumbered.groups()[1:] == v[0][1:] for v in death_locators.values())):
            unnumbered = None
        ref = ordinary_act_ref(value) or DOTTED_ACT_REF.fullmatch(value)
        if unnumbered:
            _, scan, row = unnumbered.groups()
            identity = (f'scan {scan}, row {row}',)
        elif ref:
            identity = (decimal_identity(ref.group(1)).lstrip('0') or '0',
                        decimal_identity(ref.group(2)))
        else:
            ref = uncertain_act_ref(value) or inserted_act_ref(value)
            if not ref:
                continue
            identity = ref.groups()
        if not unit:
            continue
        key = (unit, *identity)
        locator = marriage_40_duplicate_locator(path.relative_to(root), meta)
        prior = seen.setdefault(key, [])
        conflict = next((other for other, other_locator in prior
                         if not locator or not other_locator or locator == other_locator), None)
        if conflict is not None:
            yield (f'{path.relative_to(root)}: duplicate act identity {"/".join(identity)}'
                   f' in unit {unit}, also in {conflict.relative_to(root)}')
        prior.append((path, locator))


def main(root='.'):
    root = Path(root)
    bad = 0
    notes = 0
    paths = tracked_acts(root)
    for path in paths:
        problems, advisories = check_file(path, root)
        for problem in problems:
            print(problem)
            bad += 1
        for advisory in advisories:
            print(advisory)
            notes += 1
    dukla = dukla_pages.discover(root)
    if dukla:
        print(f'Dukla validation: {len(dukla)} page(s)')
    for path in dukla:
        text = path.read_text(encoding='utf-8')
        for problem in dukla_pages.check_page(path, root, text, dukla_pages.frontmatter(text)):
            print(problem)
            bad += 1
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith('|') and BANNED.search(line):
                print(f'{path.relative_to(root)}:{number}: advisory: English gloss or annotation in row')
                notes += 1
    for problem in duplicate_act_findings(paths, root):
        print(problem)
        bad += 1
    print('act check:', 'FAILED' if bad else 'clean',
          f'({bad} structural findings, {notes} legacy gloss advisories)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
