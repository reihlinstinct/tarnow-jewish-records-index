#!/usr/bin/env python3
"""Write a sitemap index plus child sitemaps for the published site.

jekyll-sitemap publishes one file. At about 19.5k URLs that file is roughly
2.5 MB and Search Console reports it as unreadable, so the site ships a sitemap
index with children that stay well under a megabyte each.

The index and every child live in the sitemap/ directory, so the repository
root carries no XML at all (tools/check_root_layout.py enforces that). Search
Console submits https://<baseurl>/sitemap/sitemap.xml; a sitemap index may list
files in a subdirectory of the same site.

The URL list is enumerated from the repository tree with the rules Jekyll
applies when it builds this site:

* every .md and .html file renders as a page;
* index.md, index.html and README.md become the directory URL, and a README.md
  is only a directory index when the directory has no other index file;
* the exclude list in _config.yml is honoured, as are directories and files
  whose names start with "_" or ".";
* .md maps to .html; everything else keeps its name.

The output is deterministic: the same tree produces the same bytes.
"""
import pathlib
import re
import sys
import xml.sax.saxutils as sax

MAX_URLS_PER_CHILD = 4000
SITEMAP_DIR = 'sitemap'
INDEX_NAME = 'sitemap.xml'
CHILD_PREFIX = 'sitemap-'


def config(path):
    text = path.read_text(encoding='utf-8')
    url = re.search(r'^url:\s*(\S+)\s*$', text, re.M)
    baseurl = re.search(r'^baseurl:\s*(\S+)\s*$', text, re.M)
    exclude = re.search(r'^exclude:\s*\[(.*?)\]\s*$', text, re.M)
    if not url:
        raise SystemExit('_config.yml has no url')
    base = url.group(1).rstrip('/') + (baseurl.group(1).rstrip('/') if baseurl else '')
    excluded = {item.strip().strip('"\'') for item in exclude.group(1).split(',')} if exclude else set()
    return base, excluded


def url_for(rel):
    parts = list(rel.parts)
    if parts[-1] in ('index.md', 'index.html', 'README.md'):
        parts = parts[:-1]
        return '/'.join(parts) + '/' if parts else ''
    parts[-1] = re.sub(r'\.md$', '.html', parts[-1])
    return '/'.join(parts)


def walk(root):
    import os
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith('.'))
        for name in sorted(filenames):
            yield pathlib.Path(dirpath) / name


def collect(root):
    base, excluded = config(root / '_config.yml')
    urls = set()
    for path in walk(root):
        rel = path.relative_to(root)
        if rel.parts[0] in excluded:
            continue
        if any(part.startswith('_') or part.startswith('.') for part in rel.parts):
            continue
        if rel.as_posix() in excluded:
            continue
        if path.suffix.lower() not in ('.html', '.md'):
            continue
        if rel.parts[-1] == 'README.md':
            siblings = {item.name.lower() for item in path.parent.iterdir() if item.is_file()}
            if any(name.startswith('index.') for name in siblings):
                continue
        urls.add(base + '/' + url_for(rel))
    return sorted(urls)


def group_of(url, base):
    rest = url[len(base) + 1:]
    first = rest.split('/')[0]
    return first or 'pages'


def write_children(root, urls, base):
    groups = {}
    for url in urls:
        groups.setdefault(group_of(url, base), []).append(url)
    written = []
    for name in sorted(groups):
        chunk = groups[name]
        pieces = [chunk[i:i + MAX_URLS_PER_CHILD] for i in range(0, len(chunk), MAX_URLS_PER_CHILD)]
        for number, piece in enumerate(pieces, 1):
            filename = CHILD_PREFIX + name + '.xml' if len(pieces) == 1 else CHILD_PREFIX + name + '-' + str(number) + '.xml'
            body = ['<?xml version="1.0" encoding="UTF-8"?>',
                    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
            for url in piece:
                body.append('  <url>')
                body.append('    <loc>' + sax.escape(url) + '</loc>')
                body.append('  </url>')
            body.append('</urlset>')
            target = root / SITEMAP_DIR / filename
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('\n'.join(body) + '\n', encoding='utf-8')
            written.append((filename, len(piece)))
    return written


def write_index(root, children, base):
    body = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for filename, _ in children:
        body.append('  <sitemap>')
        body.append('    <loc>' + sax.escape(base + '/' + SITEMAP_DIR + '/' + filename) + '</loc>')
        body.append('  </sitemap>')
    body.append('</sitemapindex>')
    target = root / SITEMAP_DIR / INDEX_NAME
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('\n'.join(body) + '\n', encoding='utf-8')


def prune(root, children):
    """Delete stale child files and any XML left at the repository root.

    The root used to hold the index and the children; a branch that predates the
    move would put them back, so the root copies are removed here as well.
    """
    keep = {INDEX_NAME} | {name for name, _ in children}
    for path in (root / SITEMAP_DIR).glob(CHILD_PREFIX + '*.xml'):
        if path.name not in keep:
            path.unlink()
    for path in list(root.glob(CHILD_PREFIX + '*.xml')) + [root / INDEX_NAME]:
        if path.exists():
            path.unlink()


def main(argv):
    root = pathlib.Path(argv[1] if len(argv) > 1 else '.')
    urls = collect(root)
    base, _ = config(root / '_config.yml')
    children = write_children(root, urls, base)
    write_index(root, children, base)
    prune(root, children)
    total = sum(count for _, count in children)
    print('sitemap: %d URLs in %d child file(s), %d listed' % (len(urls), len(children), total))
    if total != len(urls):
        raise SystemExit('child sitemaps do not cover every URL')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
