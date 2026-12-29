"""Tests for tools/build_sitemap.py."""
import pathlib
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import build_sitemap  # noqa: E402

NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'


def write(root, rel, text='# page\n'):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


class UrlMappingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        (self.root / '_config.yml').write_text(
            'url: https://example.test\n'
            'baseurl: /site\n'
            'exclude: [tools, tests, CONTRIBUTING.md]\n', encoding='utf-8')

    def tearDown(self):
        self.tmp.cleanup()

    def test_markdown_becomes_html(self):
        write(self.root, 'sanok/p001.md')
        self.assertEqual(build_sitemap.collect(self.root),
                         ['https://example.test/site/sanok/p001.html'])

    def test_index_and_readme_become_directory_urls(self):
        write(self.root, 'index.md')
        write(self.root, 'sanok/index.md')
        write(self.root, 'sanok/424/README.md')
        self.assertEqual(build_sitemap.collect(self.root), [
            'https://example.test/site/',
            'https://example.test/site/sanok/',
            'https://example.test/site/sanok/424/',
        ])

    def test_readme_yields_to_a_real_index(self):
        write(self.root, 'sanok/README.md')
        write(self.root, 'sanok/index.md')
        self.assertEqual(build_sitemap.collect(self.root), ['https://example.test/site/sanok/'])

    def test_exclude_list_and_underscore_directories(self):
        write(self.root, 'tools/build.md')
        write(self.root, 'tests/test.md')
        write(self.root, 'CONTRIBUTING.md')
        write(self.root, '_layouts/base.html')
        write(self.root, 'keep.md')
        self.assertEqual(build_sitemap.collect(self.root), ['https://example.test/site/keep.html'])

    def test_non_page_files_are_ignored(self):
        write(self.root, 'manifest.json', '{}')
        write(self.root, 'scan.png', 'x')
        self.assertEqual(build_sitemap.collect(self.root), [])


class SplitTest(unittest.TestCase):
    def test_children_stay_under_the_cap_and_cover_every_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / '_config.yml').write_text(
                'url: https://example.test\nbaseurl: /site\n', encoding='utf-8')
            for i in range(build_sitemap.MAX_URLS_PER_CHILD + 5):
                write(root, 'tarnow/act-%05d.md' % i)
            write(root, 'index.md')
            urls = build_sitemap.collect(root)
            base, _ = build_sitemap.config(root / '_config.yml')
            children = build_sitemap.write_children(root, urls, base)
            build_sitemap.write_index(root, children, base)
            self.assertEqual(sum(count for _, count in children), len(urls))
            self.assertTrue(all(count <= build_sitemap.MAX_URLS_PER_CHILD for _, count in children))
            index = ET.parse(root / build_sitemap.SITEMAP_DIR / 'sitemap.xml').getroot()
            listed = [node.find(NS + 'loc').text for node in index.findall(NS + 'sitemap')]
            self.assertEqual(len(listed), len(children))
            self.assertTrue(all('/site/sitemap/' in url for url in listed))
            seen = set()
            for url in listed:
                name = url.rsplit('/', 1)[1]
                tree = ET.parse(root / build_sitemap.SITEMAP_DIR / name).getroot()
                for node in tree.findall(NS + 'url'):
                    seen.add(node.find(NS + 'loc').text)
            self.assertEqual(seen, set(urls))

    def test_stale_children_are_pruned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / '_config.yml').write_text('url: https://example.test\n', encoding='utf-8')
            write(root, 'keep.md')
            stale = root / build_sitemap.SITEMAP_DIR / 'sitemap-gone.xml'
            stale.parent.mkdir(parents=True, exist_ok=True)
            stale.write_text('<urlset/>', encoding='utf-8')
            urls = build_sitemap.collect(root)
            base, _ = build_sitemap.config(root / '_config.yml')
            children = build_sitemap.write_children(root, urls, base)
            build_sitemap.write_index(root, children, base)
            build_sitemap.prune(root, children)
            self.assertFalse(stale.exists())

    def test_root_xml_left_by_an_old_branch_is_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / '_config.yml').write_text('url: https://example.test\n', encoding='utf-8')
            write(root, 'keep.md')
            write(root, 'sitemap.xml', '<sitemapindex/>')
            write(root, 'sitemap-tarnow-1.xml', '<urlset/>')
            urls = build_sitemap.collect(root)
            base, _ = build_sitemap.config(root / '_config.yml')
            children = build_sitemap.write_children(root, urls, base)
            build_sitemap.write_index(root, children, base)
            build_sitemap.prune(root, children)
            self.assertFalse((root / 'sitemap.xml').exists())
            self.assertFalse((root / 'sitemap-tarnow-1.xml').exists())
            self.assertTrue((root / build_sitemap.SITEMAP_DIR / 'sitemap.xml').exists())

    def test_urls_are_xml_escaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / '_config.yml').write_text('url: https://example.test\n', encoding='utf-8')
            urls = ['https://example.test/a?b=1&c=2']
            base, _ = build_sitemap.config(root / '_config.yml')
            children = build_sitemap.write_children(root, urls, base)
            tree = ET.parse(root / build_sitemap.SITEMAP_DIR / children[0][0]).getroot()
            self.assertEqual(tree.find(NS + 'url').find(NS + 'loc').text, urls[0])


if __name__ == '__main__':
    unittest.main()
