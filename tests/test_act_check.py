"""Regression tests for tools/act_check.py.

Covers the gap Pally flagged after the 1902 acts 7-12 delta review:
index-fresh regenerates only the surname index from indexes/*/scan-*.md,
so no CI check watched act-page structure. These fixtures pin the
invariants act_check now gates on.
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))

import act_check

ACT = '''---
archive: A
zespol: Z
sygnatura: S
unit: U
book: B
scan: 7
scan_url: https://example.invalid/s
unit_url: https://example.invalid/u
act: 19/1902
---

# Book, act 19/1902

| Rubryka | Wpis |
|---|---|
| Nr aktu | 19/1902 |
| Imi\u0119 dziecka | Jozef Dawid |
'''


def write(root, rel, text):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    return path


class ActCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.acts = 'tarnow/55222/acts/births-1902'

    def tearDown(self):
        self.tmp.cleanup()

    def problems(self, rel='19.md', text=ACT):
        path = write(self.root, f'{self.acts}/{rel}', text)
        problems, advisories = act_check.check_file(path, Path(self.root))
        return problems, advisories

    def test_marriage_40_preserves_only_the_documented_pair_of_literal_39s(self):
        root = Path(self.root)
        base = 'tarnow/55222/acts/marriages-1907'
        text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/40')
                .replace('unit: U', 'unit: 5832186').replace('scan: 7', 'scan: 17')
                .replace('act: 19/1902', 'act: 39/1907').replace('19/1902 |', '39 |'))
        pair = [write(root, f'{base}/act-s017-r{r}-1907.md', text) for r in (2, 3)]
        for path in pair:
            self.assertEqual(act_check.check_file(path, root), ([], []))
        self.assertEqual(list(act_check.duplicate_act_findings(pair, root)), [])
        for name, body in (
            ('act-39-1907.md', text), ('act-s017-r4-1907.md', text),
            ('act-s018-r2-1907.md', text), ('act-s017-r2-1908.md', text),
            ('act-s017-r2-1907.md', text.replace('scan: 17', 'scan: 18')),
            ('act-s017-r2-1907.md', text.replace('unit: 5832186', 'unit: 5832185')),
            ('act-s017-r2-1907.md', text.replace('0/-/40', '0/-/41')),
            ('act-s017-r2-1907.md', text.replace('39/1907', '38/1907')),
            ('act-s017-r2-1907.md', text.replace('39 |', '38 |')),
            ('act-s017-r2-1907.md', text.replace('39 |', '39/1907 |')),
            ('act-s017-r2-1907.md', text + '| Nr aktu | 39 |\n'),
        ):
            with self.subTest(name=name, body=body):
                p = write(root, f'{base}/{name}', body)
                self.assertTrue(act_check.check_file(p, root)[0])
        pair = [write(root, f'{base}/act-s017-r{r}-1907.md', text) for r in (2, 3)]
        alias = write(root, f'{base}/act-39-1907.md', text)
        wrong_dir = write(root, 'tarnow/55222/acts/marriages-1908/act-s017-r2-1907.md', text)
        self.assertTrue(act_check.check_file(wrong_dir, root)[0])
        self.assertTrue(list(act_check.duplicate_act_findings(pair + [wrong_dir], root)))
        conflicts = list(act_check.duplicate_act_findings(pair + [alias], root))
        self.assertTrue(conflicts)
        self.assertIn('duplicate act identity 39/1907', conflicts[0])

    def test_marriage_40_detects_unicode_decimal_aliases_of_the_documented_pair(self):
        root = Path(self.root)
        base = 'tarnow/55222/acts/marriages-1907'
        text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/40')
                .replace('unit: U', 'unit: 5832186').replace('scan: 7', 'scan: 17')
                .replace('act: 19/1902', 'act: 39/1907').replace('19/1902 |', '39 |'))
        pair = [write(root, f'{base}/act-s017-r{r}-1907.md', text) for r in (2, 3)]
        for digit, year in (('３９', '1907'), ('٠٣٩', '1907'), ('3９', '１９０７')):
            with self.subTest(number=digit, year=year):
                alias = write(root, f'{base}/act-{digit}-{year}.md',
                              text.replace('39/1907', f'{digit}/{year}')
                                  .replace('| 39 |', f'| {digit} |'))
                self.assertTrue(act_check.check_file(alias, root)[0])
                findings = list(act_check.duplicate_act_findings(pair + [alias], root))
                self.assertTrue(findings)
                self.assertIn('duplicate act identity 39/1907', findings[0])

    def test_clean_act_page_passes(self):
        problems, advisories = self.problems()
        self.assertEqual(problems, [])
        self.assertEqual(advisories, [])

    def test_row_without_closing_pipe_is_caught(self):
        # A last row whose closing pipe is missing parses as a row with its
        # cells intact, so nothing caught it until 21 Tarnów 1893 pages landed
        # with the Uwaga cell running to the end of the line.
        problems, _ = self.problems(
            text=ACT.replace('| Imię dziecka | Jozef Dawid |', '| Imię dziecka | Jozef Dawid')
        )
        self.assertTrue(any('no closing pipe' in p for p in problems), problems)

    def test_clean_row_keeps_its_closing_pipe_check_quiet(self):
        problems, _ = self.problems()
        self.assertFalse(any('closing pipe' in p for p in problems))

    def test_act_number_mismatch_is_caught(self):
        problems, _ = self.problems(text=ACT.replace('act: 19/1902', 'act: 20/1902'))
        self.assertTrue(any('file name act' in p for p in problems))

    def test_nr_aktu_row_mismatch_is_caught(self):
        problems, _ = self.problems(text=ACT.replace('| Nr aktu | 19/1902 |', '| Nr aktu | 18 |'))
        self.assertTrue(any('"Nr aktu" row' in p for p in problems))

    def test_nr_aktu_explicit_year_mismatch_is_caught(self):
        for row in ('19/1903', '19/1903 [adnotacja]'):
            with self.subTest(row=row):
                problems, _ = self.problems(text=ACT.replace('| Nr aktu | 19/1902 |', f'| Nr aktu | {row} |'))
                self.assertTrue(any('does not match act 19/1902' in p for p in problems))

    def test_nr_aktu_number_only_is_accepted(self):
        problems, _ = self.problems(text=ACT.replace('| Nr aktu | 19/1902 |', '| Nr aktu | 19 |'))
        self.assertEqual(problems, [])

    def test_missing_nr_aktu_row_is_caught(self):
        problems, _ = self.problems(text=ACT.replace('| Nr aktu | 19/1902 |\n', ''))
        self.assertTrue(any('no "Nr aktu" table row' in p for p in problems))

    def test_missing_identity_key_is_caught(self):
        problems, _ = self.problems(text=ACT.replace('scan_url: https://example.invalid/s\n', ''))
        self.assertTrue(any('frontmatter missing scan_url' in p for p in problems))

    def test_sub_entry_separator_is_not_a_column_break(self):
        text = ACT.replace('| Imi\u0119 dziecka | Jozef Dawid |',
                           '| (\u015bwiadkowie) | A w Tarnowie || B w Tarnowie |')
        problems, _ = self.problems(text=text)
        self.assertEqual(problems, [])

    def test_english_gloss_is_advisory_not_failure(self):
        text = ACT.replace('| Imi\u0119 dziecka | Jozef Dawid |',
                           '| Dzieci nie\u017cywo urodzone | nie \u017cywo urodzone (stillborn) |')
        problems, advisories = self.problems(text=text)
        self.assertEqual(problems, [])
        self.assertEqual(len(advisories), 1)

    def test_non_act_cover_page_needs_no_act_number(self):
        cover = ACT.replace('act: 19/1902\n', '').replace('scan: 7\n', 'scan: 1\npages: none\nletters: none\nyears: none\n')
        path = write(self.root, f'{self.acts}/scan-001.md', cover)
        problems, _ = act_check.check_file(path, Path(self.root))
        self.assertEqual(problems, [])

    def test_unclassifiable_page_is_caught(self):
        text = ACT.replace('act: 19/1902', 'act: unclear')
        problems, _ = self.problems(text=text)
        self.assertTrue(any('cannot classify' in p for p in problems))

    def test_parenthesised_act_number_is_not_a_non_act_marker(self):
        for value in ('(19/1902)', 'none (19/1902)'):
            problems, _ = self.problems(text=ACT.replace('act: 19/1902', f'act: {value}'))
            self.assertTrue(any('cannot classify' in p for p in problems), value)

    def test_nr_aktu_prefix_is_not_enough(self):
        text = ACT.replace('act: 19/1902', 'act: 1/1902')
        problems, _ = self.problems(rel='1.md', text=text)
        self.assertFalse(any('file name act' in p for p in problems))
        self.assertTrue(any('"Nr aktu" row' in p for p in problems))

    def test_unterminated_frontmatter_is_caught(self):
        broken = ACT.replace('act: 19/1902\n---\n', 'act: 19/1902\n')
        problems, _ = self.problems(text=broken)
        self.assertTrue(any('closing delimiter' in p for p in problems))

    def test_body_rule_line_does_not_close_frontmatter(self):
        broken = ACT.replace('act: 19/1902\n---\n', 'act: 19/1902\n')
        problems, _ = self.problems(text=broken + '\n---\n')
        self.assertTrue(any('closing delimiter' in p for p in problems))

    def test_nr_aktu_bracketed_annotation_passes(self):
        text = ACT.replace('| Nr aktu | 19/1902 |', '| Nr aktu | 19/1902 [uwaga do numeru] |')
        problems, _ = self.problems(text=text)
        self.assertEqual(problems, [])

    def test_nr_aktu_digits_running_into_letter_fail(self):
        text = ACT.replace('| Nr aktu | 19/1902 |', '| Nr aktu | 19a/1902 |')
        problems, _ = self.problems(text=text)
        self.assertTrue(any('"Nr aktu" row' in p for p in problems))

    def test_literal_dot_passes_only_after_matching_act(self):
        for row, allowed in [('19.', True), ('19. [uwaga]', True),
                             ('19/1902.', True), ('18.', False),
                             ('19/1903.', False), ('19..', False),
                             ('19.6', False), ('19.a', False)]:
            with self.subTest(row=row):
                text = ACT.replace('| Nr aktu | 19/1902 |', f'| Nr aktu | {row} |')
                self.assertEqual(not self.problems(text=text)[0], allowed)

    def test_inserted_card_requires_quoted_uncertainty_matching_name_scan_and_row(self):
        path = 'act-wkladka-s013-1854.md'
        text = (ACT.replace('act: 19/1902', 'act: "26 [?]/1854"')
                .replace('scan: 7', 'scan: 13')
                .replace('| Nr aktu | 19/1902 |', '| Nr aktu | 26 [?] |'))
        self.assertEqual(self.problems(rel=path, text=text)[0], [])
        for name, body, expected in (
            ('26.md', text, 'matching scan-qualified'),
            ('act-wkladka-s014-1854.md', text, 'matching scan-qualified'),
            ('act-wkladka-s013-1855.md', text, 'matching scan-qualified'),
            (path, text.replace('scan: 13', 'scan: 0'), 'matching scan-qualified'),
            (path, text.replace('scan: 13', 'scan: 013'), 'matching scan-qualified'),
            (path, text.replace('"26 [?]/1854"', '26 [?]/1854'), 'cannot classify'),
            (path, text.replace('"26 [?]/1854"', '26/1854'), 'cannot classify'),
            ('26.md', text.replace('"26 [?]/1854"', 'none (26 [?]/1854)\npages: test'), 'cannot classify'),
            (path, text.replace('26 [?] |', '26 |'), 'does not match'),
            (path, text.replace('26 [?] |', '27 [?] |'), 'does not match'),
            (path, text.replace('26 [?] |', '26 [?]/1855 |'), 'does not match'),
        ):
            with self.subTest(name=name, expected=expected):
                self.assertTrue(any(expected in e for e in self.problems(rel=name, text=body)[0]))

    def test_every_act_number_row_in_a_multitable_page_is_validated(self):
        second = '\n## Second entry\n\n| Rubryka | Wpis |\n|---|---|\n| Nr aktu | 19 |\n'
        self.assertEqual(self.problems(text=ACT+second)[0], [])
        for text in (ACT.replace('19/1902 |', '18 |')+second, ACT+second.replace('19 |', '18 |')):
            with self.subTest(text=text):
                errors, _ = self.problems(text=text)
                self.assertEqual(len(errors), 1)
                self.assertIn('does not match act 19/1902', errors[0])

    def test_duplicate_identity_is_per_unit_and_per_file(self):
        original = write(self.root, f'{self.acts}/act-19-1902.md', ACT)
        other_unit = write(self.root, f'{self.acts}/scan-19-1902.md', ACT.replace('unit: U', 'unit: V'))
        duplicate = write(self.root, f'{self.acts}/alternate-19-1902.md', ACT.replace('act: 19/1902', 'act: "19/1902"'))
        fn = act_check.duplicate_act_findings
        self.assertEqual(list(fn([original, original, other_unit], Path(self.root))), [])
        errors = list(fn([duplicate, original, other_unit], Path(self.root)))
        self.assertEqual(len(errors), 1)
        self.assertIn('duplicate act identity 19/1902 in unit U', errors[0])
        self.assertIn('alternate-19-1902.md', errors[0])
        duplicate.write_text(ACT.replace('act: 19/1902', 'act: 19./1902'), encoding='utf-8')
        self.assertEqual(len(list(fn([duplicate, original], Path(self.root)))), 1)
    def test_struck_numeric_preface_preserves_active_act_validation(self):
        for row, allowed in [('~~25~~ 19', True), ('~~25~~ 19/1902 [note]', True),
                             ('~~25~~ 18', False), ('~~25~~ 19/1903', False),
                             ('~~25~~19', False), ('~~25~~', False),
                             ('~~19~~ 19', False), ('~~note~~ 19', False),
                             ('~~25~~ ~~19~~', False), ('~~25~~ 19x', False),
                             ('~~25~~ ~~24~~ 19', False)]:
            with self.subTest(row=row):
                text = ACT.replace('| Nr aktu | 19/1902 |', f'| Nr aktu | {row} |')
                errors, _ = self.problems(text=text)
                if allowed:
                    self.assertEqual(errors, [])
                else:
                    self.assertTrue(any('Nr aktu' in e for e in errors))

    def test_paired_quotes_on_ordinary_act_are_not_a_non_act_signal(self):
        for scalar in ('"19/1902"', "'19/1902'"):
            with self.subTest(scalar=scalar):
                text = ACT.replace('act: 19/1902', f'act: {scalar}\npages: test')
                self.assertEqual(self.problems(text=text)[0], [])
                self.assertTrue(any('file name act' in e for e in self.problems(rel='18.md', text=text)[0]))
                self.assertTrue(any('Nr aktu' in e for e in self.problems(text=text.replace('19/1902 |', '18/1902 |'))[0]))

    def test_non_act_signals_cannot_mask_malformed_frontmatter(self):
        for value in ('19/1902.', '"19./1902"', '19/1902x', '19../1902',
                      '"19/1902\'', '[?]6/1860', 'unclear', 'none (19./1902)',
                      'none (cover) junk'):
            for path, extra in (('19.md', '\npages: test'), ('front-matter.md', '')):
                with self.subTest(value=value, path=path):
                    text = ACT.replace('act: 19/1902', f'act: {value}{extra}')
                    self.assertTrue(any('cannot classify' in e for e in self.problems(rel=path, text=text)[0]))

    def test_explicit_non_act_metadata_remains_supported(self):
        for marker in ('none', 'none (cover sheet)', '(inserted sheet)'):
            with self.subTest(marker=marker):
                text = ACT.replace('act: 19/1902', f'act: {marker}\npages: none')
                self.assertEqual(self.problems(rel='scan-003.md', text=text)[0], [])

    def test_literal_dotted_frontmatter_requires_numeric_filename_and_matching_rubric(self):
        text = (ACT.replace('act: 19/1902', 'act: 19./1902')
                .replace('| Nr aktu | 19/1902 |', '| Nr aktu | 19. |'))
        self.assertEqual(self.problems(rel='act-19-1902.md', text=text)[0], [])
        for path, raw in (
            ('19.md', text), ('act-18-1902.md', text), ('act-19-1903.md', text),
            ('act-19-1902.md', text.replace('19. |', '19 |')),
            ('act-19-1902.md', text.replace('19. |', '18. |')),
            ('act-19-1902.md', text.replace('19./1902', '19../1902')),
            ('act-19-1902.md', text.replace('19./1902', '19../1902\npages: test')),
            ('act-19-1902.md', text.replace('19./1902', '(19./1902)')),
        ):
            with self.subTest(path=path, text=raw):
                self.assertTrue(self.problems(rel=path, text=raw)[0])

    def test_uncertain_retrospective_requires_matching_scan_year_and_rubric(self):
        path = 'act-retrospektywny-s032-1860.md'
        text = (ACT.replace('act: 19/1902', 'act: "[?]6/1860"')
                .replace('scan: 7', 'scan: 32')
                .replace('| Nr aktu | 19/1902 |', '| Nr aktu | [?]6 [uwaga] |'))
        self.assertEqual(self.problems(rel=path, text=text)[0], [])
        for file, raw in [
            ('46.md', text),
            ('46.md', text.replace('"[?]6/1860"', '[?]6/1860\npages: test')),
            ('act-retrospektywny-s033-1860.md', text),
            ('act-retrospektywny-s032-1861.md', text),
            (path, text.replace('scan: 32', 'scan: 31')),
            (path, text.replace('"[?]6/1860"', '[?]6/1860')),
            (path, text.replace('"[?]6/1860"', '46/1860')),
            (path, text.replace('| [?]6 [uwaga]', '| 46 [uwaga]')),
            (path, text.replace('| [?]6 [uwaga]', '| [?]7 [uwaga]')),
            (path, text.replace('| [?]6 [uwaga]', '| [?]6/1861 [uwaga]')),
            (path, text.replace('| [?]6 [uwaga]', '| [?]66 [uwaga]')),
            (path, text.replace('unit: U\n', '')),
        ]:
            with self.subTest(file=file, text=raw):
                self.assertTrue(self.problems(rel=file, text=raw)[0])

    def test_parenthesised_act_with_trailing_text_fails(self):
        for value in ('(19/1902) copy', 'none (19/1902) extra'):
            problems, _ = self.problems(text=ACT.replace('act: 19/1902', f'act: {value}'))
            self.assertTrue(any('cannot classify' in p for p in problems), value)


    def test_marriage_29_number_label_uses_existing_number_and_year_validation(self):
        self.acts = 'tarnow/55222/acts/marriages-1877-1892'
        label = '1. Liczba porządkowa / Fortlaufende Zahl'
        text = (ACT.replace('19/1902', '19/1877').replace('sygnatura: S', 'sygnatura: 33/276/0/-/29')
                .replace('unit: U', 'unit: 5832173')
                .replace('| Nr aktu |', f'| {label} |'))
        self.assertEqual(self.problems(rel='act-19-1877.md', text=text)[0], [])
        for row in ('18', '19/1878', '19a', '19/1877x'):
            with self.subTest(row=row):
                changed = text.replace(f'| {label} | 19/1877 |', f'| {label} | {row} |')
                self.assertTrue(any('does not match act 19/1877' in e for e in self.problems(text=changed)[0]))
        self.assertTrue(any('does not match act 19/1877' in e for e in self.problems(
            text=text+f'| {label} | 18 |\n')[0]))
        for altered in (text.replace('5832173', '5832172'), text.replace('/-/29', '/-/28'),
                        text.replace('Fortlaufende Zahl', 'Fortlaufende Nummer')):
            self.assertTrue(any('no ' in e and 'table row' in e for e in self.problems(text=altered)[0]))
        self.acts = 'tarnow/55222/acts/marriages-1849-1876'
        self.assertTrue(any('no "Nr aktu"' in e for e in self.problems(text=text)[0]))


    def test_unnumbered_marriage_29_requires_locator_and_literal_glyph(self):
        self.acts = 'tarnow/55222/acts/marriages-1877-1892'
        path = 'act-s060-r4-1883.md'
        identity = 'bez numeru (1883, skan 60, wiersz 4)'
        label = act_check.MARRIAGE_29_NUMBER_LABEL
        glyph = act_check.UNNUMBERED_29_GLYPH
        text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/29')
                .replace('unit: U', 'unit: 5832173').replace('scan: 7', 'scan: 60')
                .replace('act: 19/1902', f'act: {identity}')
                .replace('| Nr aktu | 19/1902 |', f'| {label} | {glyph} |'))
        self.assertEqual(self.problems(path, text)[0], [])
        self.assertEqual(self.problems('act-s060-r5-1883.md', text.replace('wiersz 4', 'wiersz 5'))[0], [])
        for name, body in (
            ('act-s059-r4-1883.md', text), ('act-s060-r4-1884.md', text),
            ('act-s060-r5-1883.md', text), ('act-4-1883.md', text),
            (path, text.replace('scan: 60', 'scan: 59')),
            (path, text.replace('5832173', '5832172')),
            (path, text.replace('/-/29', '/-/28')),
            (path, text.replace(identity, 'none (cover)')),
            (path, text.replace(identity, '4/1883')),
            (path, text.replace(glyph, '34')),
            (path, text.replace(glyph, '')),
            (path, text.replace(label, 'Nr aktu')),
            (path, text + '| Nr aktu | 34 |\n'),
            (path, text + f'| {label} | {glyph} |\n'),
        ):
            with self.subTest(name=name, body=body):
                self.assertTrue(self.problems(name, body)[0])
        first = write(self.root, f'{self.acts}/{path}', text)
        second = write(self.root, f'{self.acts}/act-s060-r4-1884.md', text.replace('1883', '1884'))
        self.assertTrue(list(act_check.duplicate_act_findings([first, second], Path(self.root))))
        self.acts = 'tarnow/55222/acts/marriages-1849-1876'
        self.assertTrue(self.problems(path, text)[0])


    def test_first_documented_unnumbered_death_51_act(self):
        self.acts = 'tarnow/55222/acts/deaths-1880-1887'
        path = 'act-s136-r5-1883.md'
        url = 'https://photos.szukajwarchiwach.gov.pl/764f756dab928a0430b75bc646534004ab292d2959410046988c587ce5f9f5cb_max'
        identity = 'bez numeru (1883, skan 136, wiersz 5)'
        glyph = '[przekreślona pętla]'
        text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/51')
                .replace('unit: U', 'unit: 5832198').replace('scan: 7', 'scan: 136\npages: 266-267')
                .replace('act: 19/1902', f'act: "{identity}"')
                .replace('scan_url: https://example.invalid/s',
                         f'scan_url: {url}')
                .replace('| Nr aktu | 19/1902 |', f'| Nr aktu | {glyph} |'))
        self.assertEqual(self.problems(path, text)[0], [])
        for other_path, body in (
            ('act-s136-r4-1883.md', text.replace('wiersz 5', 'wiersz 4')),
            ('act-s137-r5-1883.md', text.replace('skan 136', 'skan 137').replace('scan: 136', 'scan: 137')),
            ('act-s136-r5-1884.md', text.replace('1883', '1884')),
            ('act-5-1883.md', text),
            (path, text.replace('unit: 5832198', 'unit: 5832197')),
            (path, text.replace('/-/51', '/-/50')),
            (path, text.replace('scan: 136', 'scan: 135')),
            (path, text.replace('266-267', '264-265')),
            (path, text.replace('wiersz 5', 'wiersz 6')),
            (path, text.replace('1883', '1884')),
            (path, text.replace(url, 'https://example.invalid/other')),
            (path, text.replace(f'"{identity}"', '5/1883').replace(glyph, '5')),
            (path, text.replace(f'"{identity}"', 'none (cover)')),
            (path, text.replace(glyph, '23')),
            (path, text.replace(glyph, '')),
            (path, text.replace('Nr aktu', act_check.MARRIAGE_29_NUMBER_LABEL)),
            (path, text + '| Nr aktu | 23 |\n'),
            (path, text + f'| Nr aktu | {glyph} |\n'),
        ):
            with self.subTest(path=other_path, body=body):
                self.assertTrue(self.problems(other_path, body)[0])
        first = write(self.root, f'{self.acts}/{path}', text)
        alias = write(self.root, f'{self.acts}/act-s136-r5-1884.md', text.replace('1883', '1884'))
        self.assertTrue(list(act_check.duplicate_act_findings([first, alias], Path(self.root))))
        self.acts = 'tarnow/55222/acts/deaths-1877-1880'
        self.assertTrue(self.problems(path, text)[0])


    def test_second_documented_unnumbered_death_51_act(self):
        self.acts = 'tarnow/55222/acts/deaths-1880-1887'
        path = 'act-s154-r6-1883.md'
        text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/51')
                .replace('unit: U', 'unit: 5832198').replace('scan: 7', 'scan: 154\npages: 302-303')
                .replace('act: 19/1902', "act: 'bez numeru (1883, skan 154, wiersz 6)'")
                .replace('https://example.invalid/s',
                         'https://photos.szukajwarchiwach.gov.pl/bce0b93d1d5f054be42a98be749d108957db3cbf2a30ece83d435e9a6badd70a_max')
                .replace('| Nr aktu | 19/1902 |', '| Nr aktu | [przekreślona pętla] |'))
        self.assertEqual(self.problems(path, text)[0], [])
        for name, body in (
            ('act-s154-r5-1883.md', text.replace('wiersz 6', 'wiersz 5')),
            ('act-s155-r6-1883.md', text.replace('154', '155')),
            ('act-s154-r6-1884.md', text.replace('1883', '1884')),
            (path, text.replace('302-303', '300-301')),
            (path, text.replace('bce0b93d', 'aae0b93d')),
            (path, text.replace('[przekreślona pętla]', '131')),
            (path, text.replace('skan 154, wiersz 6', 'skan 136, wiersz 5')),
        ):
            with self.subTest(name=name, body=body):
                self.assertTrue(self.problems(name, body)[0])
        first_url = 'https://photos.szukajwarchiwach.gov.pl/764f756dab928a0430b75bc646534004ab292d2959410046988c587ce5f9f5cb_max'
        first = (text.replace('154', '136').replace('wiersz 6', 'wiersz 5').replace('302-303', '266-267')
                 .replace('https://photos.szukajwarchiwach.gov.pl/bce0b93d1d5f054be42a98be749d108957db3cbf2a30ece83d435e9a6badd70a_max', first_url))
        root = Path(self.root)
        s136 = write(root, f'{self.acts}/act-s136-r5-1883.md', first)
        s154 = write(root, f'{self.acts}/{path}', text)
        self.assertEqual(list(act_check.duplicate_act_findings([s136, s154], root)), [])
        alias = write(root, f'{self.acts}/act-s154-r6-1884.md', text.replace('1883', '1884'))
        self.assertTrue(list(act_check.duplicate_act_findings([s154, alias], root)))


    def test_third_documented_unnumbered_death_51_act(self):
        self.acts = 'tarnow/55222/acts/deaths-1880-1887'
        path = 'act-s159-r1-1883.md'
        text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/51')
                .replace('unit: U', 'unit: 5832198').replace('scan: 7', 'scan: 159\npages: 312-313')
                .replace('act: 19/1902', "act: 'bez numeru (1883, skan 159, wiersz 1)'")
                .replace('https://example.invalid/s',
                         'https://photos.szukajwarchiwach.gov.pl/68cfe4d1f32cf80864e539be2db70f530f94f700133ea786e70b8a24b921dfc4_max')
                .replace('| Nr aktu | 19/1902 |', '| Nr aktu | [przekreślona pętla] |'))
        self.assertEqual(self.problems(path, text)[0], [])
        for filename, body in (
            ('act-s159-r2-1883.md', text.replace('wiersz 1', 'wiersz 2')),
            ('act-s158-r1-1883.md', text.replace('159', '158')),
            ('act-s159-r1-1884.md', text.replace('1883', '1884')),
            (path, text.replace('312-313', '310-311')),
            (path, text.replace('68cfe4d1', '78cfe4d1')),
            (path, text.replace('[przekreślona pętla]', '155')),
            (path, text.replace('skan 159, wiersz 1', 'skan 154, wiersz 6')),
        ):
            with self.subTest(path=filename):
                self.assertTrue(self.problems(filename, body)[0])
        root = Path(self.root)
        original = write(root, f'{self.acts}/{path}', text)
        alias = write(root, f'{self.acts}/act-s159-r1-1884.md', text.replace('1883', '1884'))
        self.assertTrue(list(act_check.duplicate_act_findings([original, alias], root)))

    def test_exact_unnumbered_death_52_locators(self):
        self.acts = 'tarnow/55222/acts/deaths-1887-1895'
        fixtures = (
            ('035', '2', '1888', '64-65',
             'https://photos.szukajwarchiwach.gov.pl/43602edede38071ca0da637be72ea71f279fa98f39f37563a2c453322a4f719e_max'),
            ('039', '4', '1888', '72-73',
             'https://photos.szukajwarchiwach.gov.pl/ccaadcb24672a124fd64f7384cef8e8e9f70ea006bf451bece04f06bfc602f3d_max'),
            ('134', '2', '1890', '262-263',
             'https://photos.szukajwarchiwach.gov.pl/561e11894c935b939b4b1ccebadc313d27ac7216cb48f87403b5c91b89d83b11_max'),
            ('157', '1', '1890', '308-309',
             'https://photos.szukajwarchiwach.gov.pl/e3721e572e6c6cc10543a5579279cdc304ee36224d264ba6494dc880377ef05b_max'),
        )
        originals = []
        for pos, (scan, row, year, pages, url) in enumerate(fixtures):
            path = f'act-s{scan}-r{row}-{year}.md'
            scan_no = str(int(scan))
            identity = f'bez numeru ({year}, skan {scan_no}, wiersz {row})'
            text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/52')
                    .replace('unit: U', 'unit: 5832199')
                    .replace('scan: 7', f'scan: {scan_no}\npages: {pages}')
                    .replace('act: 19/1902', f'act: "{identity}"')
                    .replace('scan_url: https://example.invalid/s', f'scan_url: {url}')
                    .replace('| Nr aktu | 19/1902 |', '| Nr aktu | ⊖ |'))
            next_scan = str(int(scan) + 1)
            next_row = str(int(row) + 1)
            next_year = str(int(year) + 1)
            other_scan, _, _, other_pages, other_url = fixtures[(pos + 1) % len(fixtures)]
            with self.subTest(path=path):
                self.assertEqual(self.problems(path, text)[0], [])
                for name, bad in (
                    (f'act-s{next_scan.zfill(3)}-r{row}-{year}.md',
                     text.replace(f'skan {scan_no}', f'skan {next_scan}').replace(f'scan: {scan_no}', f'scan: {next_scan}')),
                    (f'act-s{scan}-r{next_row}-{year}.md', text.replace(f'wiersz {row}', f'wiersz {next_row}')),
                    (f'act-s{scan}-r{row}-{next_year}.md', text.replace(year, next_year)),
                    ('act-17-' + year + '.md', text),
                    (path, text.replace('5832199', '5832198')),
                    (path, text.replace('/-/52', '/-/51')),
                    (path, text.replace(f'scan: {scan_no}', f'scan: {int(other_scan)}')),
                    (path, text.replace(pages, other_pages)),
                    (path, text.replace(url, other_url)),
                    (path, text.replace(f'wiersz {row}', f'wiersz {next_row}')),
                    (path, text.replace(year, next_year)),
                    (path, text.replace(f'"{identity}"', f'17/{year}').replace('⊖', '17')),
                    (path, text.replace(f'"{identity}"', 'none (cover)')),
                    (path, text.replace('⊖', '17')),
                    (path, text.replace('⊖', '[przekreślona pętla]')),
                    (path, text.replace('⊖', '')),
                    (path, text + '| Nr aktu | ⊖ |\n'),
                    (path, text + '| Nr aktu | 17 |\n'),
                ):
                    with self.subTest(name=name, bad=bad):
                        self.assertTrue(self.problems(name, bad)[0])
                original = write(self.root, f'{self.acts}/{path}', text)
                alias = write(self.root, f'{self.acts}/act-s{scan}-r{row}-{next_year}.md',
                              text.replace(year, next_year))
                self.assertEqual(len(list(act_check.duplicate_act_findings([original, alias], Path(self.root)))), 1)
                originals.append(original)
                foreign = write(self.root, f'tarnow/55222/acts/deaths-1880-1887/{path}', text)
                self.assertTrue(act_check.check_file(foreign, Path(self.root))[0])
        self.assertEqual(list(act_check.duplicate_act_findings(originals, Path(self.root))), [])

    def test_fourth_documented_unnumbered_death_51_act(self):
        self.acts = 'tarnow/55222/acts/deaths-1880-1887'
        path = 'act-s167-r5-1883.md'
        text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/51')
                .replace('unit: U', 'unit: 5832198').replace('scan: 7', 'scan: 167\npages: 328-329')
                .replace('act: 19/1902', "act: 'bez numeru (1883, skan 167, wiersz 5)'")
                .replace('https://example.invalid/s',
                         'https://photos.szukajwarchiwach.gov.pl/f6b65be0680ff64a3c629f2a1d282aeab75a50f56fe384c60c5ff9019a0a27f5_max')
                .replace('| Nr aktu | 19/1902 |', '| Nr aktu | [przekreślona pętla] |'))
        self.assertEqual(self.problems(path, text)[0], [])
        for filename, body in (
            ('act-s167-r6-1883.md', text.replace('wiersz 5', 'wiersz 6')),
            ('act-s168-r5-1883.md', text.replace('167', '168')),
            ('act-s167-r5-1884.md', text.replace('1883', '1884')),
            (path, text.replace('328-329', '330-331')),
            (path, text.replace('f6b65be0', '18cfe4d1')),
            (path, text.replace('[przekreślona pętla]', '206')),
            (path, text.replace('skan 167, wiersz 5', 'skan 154, wiersz 6')),
        ):
            with self.subTest(path=filename):
                self.assertTrue(self.problems(filename, body)[0])
        root = Path(self.root)
        original = write(root, f'{self.acts}/{path}', text)
        alias = write(root, f'{self.acts}/act-s167-r5-1884.md', text.replace('1883', '1884'))
        self.assertTrue(list(act_check.duplicate_act_findings([original, alias], root)))



    def test_scan_row_filename_keeps_existing_behavior_outside_marriage_29(self):
        self.acts = 'tarnow/55222/acts/marriages-1849-1876'
        path = 'act-s060-r4-1870.md'
        text = (ACT.replace('sygnatura: S', 'sygnatura: 33/276/0/-/28')
                .replace('unit: U', 'unit: 5832172').replace('scan: 7', 'scan: 60')
                .replace('19/1902', '4/1870'))
        self.assertEqual(self.problems(path, text)[0], [])
        for marker in ('none (cover sheet)', '(inserted sheet)', 'none\npages: none'):
            self.assertEqual(self.problems(path, text.replace('act: 4/1870', f'act: {marker}'))[0], [])
        self.assertTrue(self.problems(path, text.replace('act: 4/1870',
            'act: bez numeru (1870, skan 60, wiersz 4)'))[0])
        self.assertTrue(self.problems(path, text.replace('| Nr aktu | 4/1870 |', '| Nr aktu | 5/1870 |'))[0])


if __name__ == '__main__':
    unittest.main()
