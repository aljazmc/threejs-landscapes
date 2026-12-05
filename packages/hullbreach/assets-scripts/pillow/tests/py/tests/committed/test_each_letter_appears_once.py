"""No letter has two glyphs, which would leave the game to pick one.

Run: python3 -m unittest discover tests/py -p test_each_letter_appears_once.py
"""
import collections
import unittest

import font_file


class EachLetterAppearsOnceTest(unittest.TestCase):

    def test_each_letter_appears_once(self):
        counts = collections.Counter(g["code"] for g in font_file.glyphs())
        self.assertEqual([code for code, n in counts.items() if n > 1], [])
