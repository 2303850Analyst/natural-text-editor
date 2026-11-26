import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from text_audit import audit, compare, extract, trim_url


class EditorialAuditTests(unittest.TestCase):
    def test_preservation(self):
        before = 'В рамках реализации проекта проверили 24 сценария. См. [1] и https://example.org/a.'
        after = 'В проекте проверили 24 сценария. См. [1] и https://example.org/a.'
        self.assertFalse(compare(before, after)['protected_tokens_changed'])

    def test_numbers_changed(self):
        result = compare('Время снизилось на 12%.', 'Время снизилось на 21%.')
        self.assertEqual(result['changes']['number']['removed'], {'12%': 1})
        self.assertEqual(result['changes']['number']['added'], {'21%': 1})

    def test_numbers_locale(self):
        tokens, _ = extract('1 000; 0,15; 26.11.2026; 3,14 %; -5; 10–20.')
        self.assertEqual(set(tokens['number']), {'1 000', '0,15', '26.11.2026', '3,14 %', '-5', '10', '20'})

    def test_duplicate_count(self):
        result = compare('12 строк. 12 записей.', '12 строк.')
        self.assertEqual(result['changes']['number']['removed'], {'12': 1})

    def test_citation_loss(self):
        self.assertEqual(compare('Тезис [2–4].', 'Тезис.')['changes']['citation']['removed'], {'[2–4]': 1})

    def test_inline_code(self):
        self.assertIn('inline_code', compare('Поле `inn`.', 'Поле `id`.')['changes'])

    def test_fenced_code(self):
        a = 'До.\n```sql\nSELECT 1;\n```\nПосле.'
        b = 'До.\n```sql\nSELECT 2;\n```\nПосле.'
        self.assertEqual(set(compare(a,b)['changes']), {'code_block'})

    def test_quote(self):
        self.assertIn('quote', compare('«Результат не доказан».', '«Результат доказан».')['changes'])

    def test_math(self):
        self.assertIn('math', compare('Формула $x+2$.', 'Формула $x+3$.')['changes'])

    def test_url_parentheses(self):
        self.assertEqual(trim_url('https://example.org/a_(b)).'), 'https://example.org/a_(b)')
        self.assertFalse(compare('[источник](https://example.org/a_(b))', 'См. https://example.org/a_(b).')['protected_tokens_changed'])

    def test_doi(self):
        self.assertIn('doi', compare('DOI: 10.1234/abc.', 'DOI: 10.1234/def.')['changes'])

    def test_editorial_hints(self):
        self.assertEqual(audit('Таким образом, вывод.')['editorial_phrase_hints'][0]['lines'], [1])
        self.assertEqual(audit('`Таким образом`')['editorial_phrase_hints'], [])

    def test_duplicate_lines(self):
        t = 'Здесь полностью повторяется одна и та же мысль.\n\nЗдесь полностью повторяется одна и та же мысль.'
        self.assertEqual(audit(t)['duplicate_prose_lines'], [[1, 3]])

    def test_invisible(self):
        self.assertEqual(audit('сло\u200bво')['invisible_character_hints'][0]['codepoint'], 'U+200B')


if __name__ == '__main__':
    unittest.main()
