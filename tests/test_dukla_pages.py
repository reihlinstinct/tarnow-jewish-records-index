import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import act_check
import dukla_pages

FIXTURE = '''---
archive: Test Archive
zespol: Synthetic collection
sygnatura: Synthetic shelf
unit: 42
kind: register
year: 1918
scan: 7
pages:
- 21
- 22
scan_url: https://photos.szukajwarchiwach.gov.pl/fake_max
unit_url: https://www.szukajwarchiwach.gov.pl/en/jednostka/-/jednostka/42
---

| Numer rejestru | Numer skorowidza | Dane |
|---|---|---|
| 9 | 4 | SYNTHETIC_ONLY |
| 9 | 7 | test \\| mark |
'''


class DuklaPagesTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.acts = 'dukla/1759/acts/deaths-1918'
        self.index = 'dukla/1759/indexes/deaths-1918'

    def put(self, name, text=FIXTURE):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')
        return p

    def test_validation_keeps_register_index_and_split_scan_sides_distinct(self):
        act = self.put(self.acts + '/scan-007.md')
        index = self.put(self.index + '/scan-007.md', FIXTURE.replace('kind: register', 'kind: index'))
        boundary = self.put(self.index + '/scan-007r.md',
                            FIXTURE.replace('kind: register', 'kind: boundary\nside: R').split('|')[0])
        nav = self.put(self.index + '/index.md', FIXTURE.replace('kind: register', 'kind: overview').split('|')[0])
        self.put('dukla/1164/acts/certyfikaty-przynaleznosci-1906-1927/scan-007.md')
        self.assertEqual(dukla_pages.discover(self.root), [act, nav, index, boundary])
        self.assertEqual(act_check.main(self.root), 0)

    def test_invalid_scan_fails_validation(self):
        for i, bad in enumerate((FIXTURE.replace('sygnatura: Synthetic shelf\n', ''),
                                 FIXTURE.replace('/jednostka/42', '/jednostka/43'),
                                 FIXTURE.replace('scan: 7', 'scan: 8'),
                                 FIXTURE.replace('year: 1918', 'year: 1919'),
                                 FIXTURE.replace('- 22', '- 23'),
                                 FIXTURE.replace('kind: register', 'kind: index'),
                                 FIXTURE.replace('| 9 | 4 | SYNTHETIC_ONLY |', '| 9 | 4 |'))):
            with self.subTest(i=i):
                p = self.put(self.acts + '/scan-007.md', bad)
                self.assertTrue(dukla_pages.check_page(p, self.root, bad, dukla_pages.frontmatter(bad)))
                self.assertNotEqual(act_check.main(self.root), 0)

    def test_unknown_death_page_paths_do_not_silently_skip_validation(self):
        paths = [self.put(self.acts + '/notes.md'),
                 self.put(self.index.replace('1918', '1918-1920') + '/scan-007.md')]
        self.assertEqual(dukla_pages.discover(self.root), paths)
        for p in paths:
            self.assertIn('unsupported Dukla death page path',
                          dukla_pages.check_page(p, self.root, FIXTURE, dukla_pages.frontmatter(FIXTURE))[0])
        self.assertNotEqual(act_check.main(self.root), 0)

    def test_untracked_pages_do_not_enter_public_search(self):
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)
        p = self.put(self.acts + '/scan-007.md')
        self.assertEqual(dukla_pages.discover(self.root), [])
        subprocess.run(['git', 'add', '--', str(p.relative_to(self.root))], cwd=self.root, check=True)
        self.assertEqual(dukla_pages.discover(self.root), [p])
