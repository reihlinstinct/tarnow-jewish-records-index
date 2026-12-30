import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import build_index  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

SCAN = '''---
archive: Test Archive
zespol: 55222
unit: 5832228
book: Indeks zgonow 1877-1899
scan: 900
pages: 1-2
scan_url: https://photos.example.gov.pl/abc123_max
letters: R
years: 1891
---

# Deaths index, scan 900

## Page 1

| Surname | Given name / note | Rok | karty | pozycyj |
|---|---|---|---|---|
| Rosenberg | Chana | 1891 | 191 | 193 |
| Rosenbluth [?] | Sara | 1891 | 144 | 215 |
'''

SCAN_NUMERIC_UNCERTAIN = '''---
archive: Test Archive
zespol: 55222
unit: 5832228
book: Indeks zgonow 1877-1899
scan: 901
pages: 1-2
scan_url: https://photos.example.gov.pl/def456_max
letters: S
years: 1898-1899
---

# Deaths index, scan 901

## Page 1

| Surname | Given name / note | Rok | karty | pozycyj |
|---|---|---|---|---|
| Schwarz | Seindel | 1898 | 184 [?] | 209 |
| Springer | Israel | 1899 | 26 | 142 [?] |
| Steiner | Mature [?] | 1886 | 328 | - |
'''


class BuildIndexTest(unittest.TestCase):
    def make_repo(self):
        tmp = Path(tempfile.mkdtemp())
        scan_dir = tmp / 'tarnow' / '55222' / 'indexes' / 'deaths-1877-1899'
        scan_dir.mkdir(parents=True)
        shutil.copytree(ROOT / '_data', tmp / '_data')
        (scan_dir / 'scan-900.md').write_text(SCAN, encoding='utf-8')
        # The repository always has a home page with one ordered marker pair;
        # the fixture mirrors that, because a missing index.md is now an error.
        (tmp / 'index.md').write_text(
            '# Home\n\n<!-- SCANLIST:BEGIN -->\n<!-- SCANLIST:END -->\n', encoding='utf-8')
        self.addCleanup(shutil.rmtree, tmp)
        return tmp

    def test_parses_rows_and_writes_pages(self):
        tmp = self.make_repo()
        names, rows = build_index.build(tmp)
        self.assertEqual((names, rows), (2, 2))
        page = (tmp / 'surnames' / 'rosenberg.md').read_text(encoding='utf-8')
        self.assertIn('| Chana | 1891 | 191 | 193 | 1 |', page)
        self.assertIn('https://photos.example.gov.pl/abc123_max', page)
        index = (tmp / 'surnames' / 'index.md').read_text(encoding='utf-8')
        self.assertIn('| Rosenberg | 1 | 1891 | [Rosenberg](rosenberg) |', index)

    def test_uncertainty_marker_names_the_field(self):
        tmp = self.make_repo()
        build_index.build(tmp)
        page = (tmp / 'surnames' / 'rosenbluth.md').read_text(encoding='utf-8')
        self.assertIn('# Rosenbluth', page)
        self.assertIn('| Sara | 1891 | 144 | 215 | 1 | surname [?] |', page)
        index = (tmp / 'surnames' / 'index.md').read_text(encoding='utf-8')
        self.assertIn('| Rosenbluth [?] |', index)

    def test_guide_panel_in_surname_pages(self):
        tmp = self.make_repo()
        build_index.build(tmp)
        page = (tmp / 'surnames' / 'rosenberg.md').read_text(encoding='utf-8')
        self.assertIn('table-guide', page)
        self.assertIn('lang="he" dir="rtl"', page)
        self.assertIn('scope="col"', page)

    def test_search_index_written(self):
        import json
        tmp = self.make_repo()
        build_index.build(tmp)
        data = json.loads((tmp / 'search-index.json').read_text(encoding='utf-8'))
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]['s'], 'Rosenberg')
        self.assertEqual(data[0]['u'], 'surnames/rosenberg')
        self.assertTrue(data[0]['o'].startswith('https://photos.example.gov.pl/'))

    def test_surname_uncertainty_in_search_data(self):
        import json
        tmp = self.make_repo()
        build_index.build(tmp)
        data = json.loads((tmp / 'search-index.json').read_text(encoding='utf-8'))
        by_surname = {e['s']: e for e in data}
        self.assertEqual(by_surname['Rosenbluth']['x'], 'surname')
        self.assertNotIn('x', by_surname['Rosenberg'])

    def test_search_result_links_carry_the_site_prefix(self):
        """The search box also renders on nested collection and act pages. A
        bare "surnames/<slug>" href resolves against the nested page there, so
        every result link has to be built from the site prefix, the same way
        the Dukla result links already are (#422)."""
        js = (ROOT / 'assets' / 'search.js').read_text(encoding='utf-8')
        self.assertIn("esc(base + '/' + r.u)", js)
        self.assertNotIn("""'<a href="' + esc(r.u) + '"'""", js)
        # The prefix comes from the script's own URL, so it is the site root
        # however deep the page that loaded it is.
        self.assertIn('document.querySelector(\'script[src$="search.js"]\')', js)

    def test_search_js_renders_uncertainty_for_every_field(self):
        js = (ROOT / 'assets' / 'search.js').read_text(encoding='utf-8')
        self.assertIn('r.x', js)
        self.assertIn('[?]', js)
        for field in ('surname', 'given', 'karty', 'pozycyj'):
            self.assertIn(f"unc(r, '{field}')", js)


class NumericUncertaintyTest(unittest.TestCase):
    """Regression: rows with [?] in karty or pozycyj must not be dropped."""

    def make_repo(self):
        tmp = Path(tempfile.mkdtemp())
        scan_dir = tmp / 'tarnow' / '55222' / 'indexes' / 'deaths-1877-1899'
        scan_dir.mkdir(parents=True)
        shutil.copytree(ROOT / '_data', tmp / '_data')
        (scan_dir / 'scan-901.md').write_text(SCAN_NUMERIC_UNCERTAIN, encoding='utf-8')
        (tmp / 'index.md').write_text(
            '# Home\n\n<!-- SCANLIST:BEGIN -->\n<!-- SCANLIST:END -->\n', encoding='utf-8')
        self.addCleanup(shutil.rmtree, tmp)
        return tmp

    def test_uncertain_karty_row_kept_with_marker(self):
        tmp = self.make_repo()
        names, rows = build_index.build(tmp)
        self.assertEqual((names, rows), (3, 3))
        page = (tmp / 'surnames' / 'schwarz.md').read_text(encoding='utf-8')
        self.assertIn('| Seindel | 1898 | 184 | 209 | 1 | karty [?] |', page)

    def test_uncertain_pozycyj_row_kept_with_marker(self):
        tmp = self.make_repo()
        build_index.build(tmp)
        page = (tmp / 'surnames' / 'springer.md').read_text(encoding='utf-8')
        self.assertIn('| Israel | 1899 | 26 | 142 | 1 | pozycyj [?] |', page)

    def test_missing_act_number_row_kept(self):
        tmp = self.make_repo()
        build_index.build(tmp)
        page = (tmp / 'surnames' / 'steiner.md').read_text(encoding='utf-8')
        self.assertIn('| Mature | 1886 | 328 | - | 1 | given [?] |', page)

    def test_given_uncertainty_in_search_data(self):
        import json
        tmp = self.make_repo()
        build_index.build(tmp)
        data = json.loads((tmp / 'search-index.json').read_text(encoding='utf-8'))
        by_surname = {e['s']: e for e in data}
        self.assertEqual(by_surname['Steiner']['x'], 'given')
        self.assertEqual(by_surname['Steiner']['p'], '-')

    def test_numeric_uncertainty_in_search_data(self):
        import json
        tmp = self.make_repo()
        build_index.build(tmp)
        data = json.loads((tmp / 'search-index.json').read_text(encoding='utf-8'))
        self.assertEqual(len(data), 3)
        by_surname = {e['s']: e for e in data}
        self.assertEqual(by_surname['Schwarz']['k'], '184')
        self.assertEqual(by_surname['Schwarz']['x'], 'karty')
        self.assertEqual(by_surname['Springer']['p'], '142')
        self.assertEqual(by_surname['Springer']['x'], 'pozycyj')

    def write_home(self, tmp, block):
        (tmp / 'index.md').write_text(block, encoding='utf-8')

    def test_scan_list_block_still_regenerates(self):
        tmp = self.make_repo()
        self.write_home(tmp, 'Home\n\n<!-- SCANLIST:BEGIN -->\nold\n<!-- SCANLIST:END -->\n')
        build_index.build(tmp)
        home = (tmp / 'index.md').read_text(encoding='utf-8')
        self.assertIn('](tarnow/', home)
        self.assertNotIn('\nold\n', home)

    def test_missing_end_marker_is_an_error(self):
        tmp = self.make_repo()
        self.write_home(tmp, 'Home\n\n<!-- SCANLIST:BEGIN -->\n')
        with self.assertRaises(build_index.ScanListError) as ctx:
            build_index.build(tmp)
        self.assertIn('found 1 start and 0 end', str(ctx.exception))

    def test_duplicate_begin_marker_is_an_error(self):
        tmp = self.make_repo()
        self.write_home(tmp, '<!-- SCANLIST:BEGIN -->\n<!-- SCANLIST:BEGIN -->\n<!-- SCANLIST:END -->\n')
        with self.assertRaises(build_index.ScanListError) as ctx:
            build_index.build(tmp)
        self.assertIn('found 2 start', str(ctx.exception))

    def test_reversed_markers_are_an_error(self):
        tmp = self.make_repo()
        self.write_home(tmp, '<!-- SCANLIST:END -->\n<!-- SCANLIST:BEGIN -->\n')
        with self.assertRaises(build_index.ScanListError) as ctx:
            build_index.build(tmp)
        self.assertIn('appears before', str(ctx.exception))

    def test_refusal_leaves_the_tree_untouched(self):
        tmp = self.make_repo()
        self.write_home(tmp, 'Home with no markers\n')
        with self.assertRaises(build_index.ScanListError):
            build_index.build(tmp)
        self.assertFalse((tmp / 'surnames').exists())
        self.assertFalse((tmp / 'search-index.json').exists())

    def test_refusal_keeps_previous_output_byte_for_byte(self):
        """The guard runs before anything is written, so a refusal must leave
        the output of an earlier run exactly as it was. A fresh fixture only
        proves nothing was created; this proves nothing was rewritten or
        deleted, which is the failure the old ordering caused."""
        tmp = self.make_repo()
        self.write_home(tmp, 'Home\n\n<!-- SCANLIST:BEGIN -->\n<!-- SCANLIST:END -->\n')
        build_index.build(tmp)
        stale = tmp / 'surnames' / 'old.md'
        stale.write_text('stale page from an earlier run\n', encoding='utf-8')
        before_page = stale.read_text(encoding='utf-8')
        before_search = (tmp / 'search-index.json').read_text(encoding='utf-8')
        before_home = (tmp / 'index.md').read_text(encoding='utf-8')

        self.write_home(tmp, 'Home with no markers\n')
        with self.assertRaises(build_index.ScanListError):
            build_index.build(tmp)

        self.assertTrue(stale.is_file())
        self.assertEqual(stale.read_text(encoding='utf-8'), before_page)
        self.assertEqual((tmp / 'search-index.json').read_text(encoding='utf-8'),
                         before_search)
        self.assertEqual((tmp / 'index.md').read_text(encoding='utf-8'),
                         'Home with no markers\n')
        self.assertNotEqual(before_home, 'Home with no markers\n')

    def test_main_returns_one_for_a_missing_home_page(self):
        tmp = self.make_repo()
        (tmp / 'index.md').unlink()
        self.assertEqual(build_index.main(str(tmp)), 1)

    def test_missing_home_page_is_an_error(self):
        tmp = self.make_repo()
        (tmp / 'index.md').unlink()
        with self.assertRaises(build_index.ScanListError) as ctx:
            build_index.build(tmp)
        self.assertIn('file is missing', str(ctx.exception))

    def test_directory_named_index_md_is_an_error(self):
        """A directory called index.md is not a missing file; it must reach the
        same refusal with a message that names the real problem."""
        tmp = self.make_repo()
        (tmp / 'index.md').unlink()
        (tmp / 'index.md').mkdir()
        with self.assertRaises(build_index.ScanListError) as ctx:
            build_index.build(tmp)
        self.assertIn('is a directory', str(ctx.exception))
        self.assertFalse((tmp / 'surnames').exists())
        self.assertFalse((tmp / 'search-index.json').exists())
        self.assertEqual(build_index.main(str(tmp)), 1)

    def test_main_reports_the_marker_error(self):
        tmp = self.make_repo()
        self.write_home(tmp, 'no markers here\n')
        self.assertEqual(build_index.main(str(tmp)), 1)

    def test_real_repo_output_is_fresh(self):
        before = {p.name: p.read_text(encoding='utf-8') for p in (ROOT / 'surnames').glob('*.md')}
        before_home = (ROOT / 'index.md').read_text(encoding='utf-8')
        before_search = (ROOT / 'search-index.json').read_text(encoding='utf-8')
        names, rows = build_index.build(ROOT)
        self.assertGreater(names, 0)
        self.assertGreater(rows, 0)
        after = {p.name: p.read_text(encoding='utf-8') for p in (ROOT / 'surnames').glob('*.md')}
        self.assertEqual(before, after, 'run tools/build_index.py and commit the result')
        self.assertEqual(before_home, (ROOT / 'index.md').read_text(encoding='utf-8'))
        self.assertEqual(before_search, (ROOT / 'search-index.json').read_text(encoding='utf-8'))

    def test_no_family_notes_in_output(self):
        for p in (ROOT / 'surnames').glob('*.md'):
            self.assertNotIn('Family notes', p.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
