import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import pii_scan  # noqa: E402


class PiiScanTest(unittest.TestCase):
    def kinds(self, text):
        return {name for _, name in pii_scan.scan_text(text)}

    def test_flags_personal_patterns(self):
        self.assertIn('email', self.kinds('write to someone@example.org'))
        self.assertIn('phone', self.kinds('call +972 54 555 0123'))
        self.assertIn('id-number', self.kinds('id 123456789'))
        self.assertIn('token', self.kinds('ghp_' + 'a' * 30))

    def test_index_rows_are_clean(self):
        self.assertEqual(self.kinds('| Rosenberg | Chana | 1891 | 191 | 193 |'), set())

    def test_scan_url_line_is_allowed(self):
        self.assertEqual(self.kinds('scan_url: https://photos.example.gov.pl/' + 'a' * 64 + '_max'), set())

    def test_repo_is_clean(self):
        self.assertEqual(pii_scan.main(str(Path(__file__).resolve().parents[1])), 0)


if __name__ == '__main__':
    unittest.main()
