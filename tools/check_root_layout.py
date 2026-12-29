#!/usr/bin/env python3
"""Fail when an XML file sits in the repository root.

The sitemap index and its children live in sitemap/, written by
tools/build_sitemap.py. Keeping the root free of XML means a transcription or
publishing branch that regenerates the old layout cannot quietly put
sitemap-*.xml back next to the pages.
"""
import pathlib
import sys


def root_xml(root):
    """Names of XML files directly inside root, sorted."""
    return sorted(path.name for path in pathlib.Path(root).iterdir()
                  if path.is_file() and path.suffix.lower() == '.xml')


def main(argv):
    root = pathlib.Path(argv[1] if len(argv) > 1 else '.')
    offenders = root_xml(root)
    if offenders:
        print('XML files are not allowed in the repository root; sitemaps belong in sitemap/:')
        for name in offenders:
            print('  ' + name)
        return 1
    print('root layout: no XML files at the repository root')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
