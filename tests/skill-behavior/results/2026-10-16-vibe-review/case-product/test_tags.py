import unittest
from tags import normalize_tag

class TagTests(unittest.TestCase):
    def test_case_and_whitespace(self):
        self.assertEqual("hello", normalize_tag(" HeLLo "))
    def test_blank(self):
        self.assertEqual("", normalize_tag("  "))
    def test_other_text(self):
        self.assertEqual("标签-a", normalize_tag(" 标签-A "))

    def test_preserves_internal_whitespace(self):
        cases = [
            (" A B ", "a b"),
            (" A  B ", "a  b"),
            ("\tA\tB\t", "a\tb"),
            (" A \t B ", "a \t b"),
        ]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(expected, normalize_tag(value))

    def test_empty_string(self):
        self.assertEqual("", normalize_tag(""))
