"""Tests for tools/check_root_layout.py."""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import check_root_layout  # noqa: E402


class RootLayoutTest(unittest.TestCase):
    def test_xml_in_the_sitemap_folder_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / 'index.md').write_text('# page\n', encoding='utf-8')
            (root / 'sitemap').mkdir()
            (root / 'sitemap' / 'sitemap.xml').write_text('<sitemapindex/>', encoding='utf-8')
            self.assertEqual(check_root_layout.root_xml(root), [])
            self.assertEqual(check_root_layout.main(['check_root_layout.py', str(root)]), 0)

    def test_xml_at_the_root_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / 'sitemap-tarnow-1.xml').write_text('<urlset/>', encoding='utf-8')
            (root / 'SITEMAP.XML').write_text('<sitemapindex/>', encoding='utf-8')
            self.assertEqual(check_root_layout.root_xml(root),
                             ['SITEMAP.XML', 'sitemap-tarnow-1.xml'])
            self.assertEqual(check_root_layout.main(['check_root_layout.py', str(root)]), 1)


if __name__ == '__main__':
    unittest.main()
