import unittest
from tags import normalize_tag

class TagTests(unittest.TestCase):
    def test_case_and_whitespace(self):
        self.assertEqual("hello", normalize_tag(" HeLLo "))
    def test_blank(self):
        self.assertEqual("", normalize_tag("  "))
    def test_other_text(self):
        self.assertEqual("标签-a", normalize_tag(" 标签-A "))
