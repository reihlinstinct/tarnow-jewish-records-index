"""Fail on personal data patterns in tracked text files: emails, phone numbers, ID-like numbers, tokens.

Pattern-only. It cannot tell living from dead people; that stays a review rule (see CONTRIBUTING.md).
"""
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    'email': re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
    'phone': re.compile(r'(?<![\w/.-])(?:\+|00)\d{1,3}[\s-]?\(?\d{1,4}\)?[\s-]?\d{3}[\s-]?\d{3,4}\b'),
    'local-phone': re.compile(r'(?<![\w/.-])0\d{1,2}[\s-]\d{3}[\s-]?\d{4}\b'),
    'id-number': re.compile(r'(?<![\w/.-])\d{9,11}(?![\w/.-])'),
    # A labelled identifier, not the Yiddish given name Pesel: the digits after
    # the label must form a number (at least five digits and separators), so
    # "Chawa Pesel 2-im. Kostrefil" in a transcription is not a finding.
    'pesel-like-label': re.compile(r'(?i)\b(?:pesel|teudat|passport|ssn)\b\s*[:=]?\s*\d[\d\s-]{4,}'),
    'token': re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|AGE-SECRET-KEY-[A-Z0-9]+|xox[abp]-[A-Za-z0-9-]{10,})\b'),
    'private-key': re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    'long-hex': re.compile(r'(?<![\w/])[0-9a-f]{40,}(?![\w])'),
}
# Archive scan URLs carry long hex ids; they are public and allowed on a scan_url line.
SKIP_LINE = re.compile(r'^\s*(?:(?:scan_url|unit_url):\s*https://|-?\s*uses:\s*[\w./-]+@[0-9a-f]{40})')
TEXT = {'.md', '.yml', '.yaml', '.txt', '.py', '.json', '.html', '.csv'}


def scan_text(text):
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        if SKIP_LINE.match(line):
            continue
        for name, pattern in PATTERNS.items():
            if pattern.search(line):
                found.append((number, name))
    return found


def tracked(root):
    out = subprocess.run(['git', 'ls-files'], cwd=root, capture_output=True, text=True, check=False)
    if out.returncode == 0 and out.stdout.strip():
        return [Path(root, p) for p in out.stdout.split('\n') if p]
    return [p for p in Path(root).rglob('*') if p.is_file() and '.git' not in p.parts]


def main(root='.'):
    bad = 0
    for path in tracked(root):
        if path.suffix.lower() not in TEXT or path.name == 'pii_scan.py' or path.name.startswith('test_'):
            continue
        if not path.exists():
            continue
        for number, name in scan_text(path.read_text(encoding='utf-8', errors='replace')):
            print(f'{path}:{number}: {name}')
            bad += 1
    print('pii scan:', 'FAILED' if bad else 'clean', f'({bad} findings)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
