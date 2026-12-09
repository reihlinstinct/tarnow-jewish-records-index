"""Fail on English glosses or annotations inside transcription table rows.

Rows in tarnow/**/scan-*.md are verbatim source language (Polish for this
register). Guide text and labels may be translated; row cells may not carry
English glosses like "(died unnamed)" or English editorial notes like
"[struck out]". Language-neutral markers ([?], a check glyph) are allowed.
"""
import re
import subprocess
import sys
from pathlib import Path

BANNED = re.compile(
    r'(?i)\b(?:died|stillborn|unnamed|without name|struck|overwritten|as written|'
    r'two surnames|two entries|margin note|margin:|above:|both marked|'
    r'surname written|check mark|checked|dto|unreadable|rewritten)\b'
)
ROW = re.compile(r'^\|(?!\s*Surname\s*\|)(?!--)')


def tracked_scans(root):
    out = subprocess.run(['git', 'ls-files', 'tarnow/**/scan-*.md'], cwd=root,
                         capture_output=True, text=True, check=False)
    files = [Path(root, p) for p in out.stdout.split('\n') if p]
    if not files:
        files = list(Path(root).glob('tarnow/**/scan-*.md'))
    return files


def main():
    root = Path(__file__).resolve().parent.parent
    bad = 0
    for path in tracked_scans(root):
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if ROW.match(line) and BANNED.search(line):
                print(f'{path.relative_to(root)}:{number}: English gloss or annotation in row')
                bad += 1
    if bad:
        print(f'{bad} row(s) flagged')
        return 1
    print('gloss check: clean')
    return 0


if __name__ == '__main__':
    sys.exit(main())
