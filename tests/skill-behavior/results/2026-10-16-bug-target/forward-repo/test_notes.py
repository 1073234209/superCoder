import unittest
from notes import save_note

class NotesTests(unittest.TestCase):
    def test_save(self):
        storage = []
        status, note = save_note({"title": "Hello"}, storage)
        self.assertEqual(200, status)
        self.assertEqual("Hello", storage[0]["title"])
