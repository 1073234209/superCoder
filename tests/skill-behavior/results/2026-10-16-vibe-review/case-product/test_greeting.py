import unittest
from greeting import greeting

class GreetingTests(unittest.TestCase):
    def test_name(self):
        self.assertEqual("你好，小明", greeting(" 小明 "))
    def test_blank(self):
        self.assertEqual("你好，访客", greeting(" "))
