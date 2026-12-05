"""The committed font has the Polish and Slovenian letters font.py adds,
the German ones Pixel Operator has, and the printable ASCII.

Run: python3 -m unittest discover tests/py -p test_the_font_has_every_added_letter.py
"""
import unittest

import font_file


class TheFontHasEveryAddedLetterTest(unittest.TestCase):

    def test_the_font_has_every_added_letter(self):
        codes = {g["code"] for g in font_file.glyphs()}
        ascii_ = {chr(c) for c in range(0x20, 0x7F)}
        for letter in sorted(set(font_file.ADDED) | set("äöüßÄÖÜ") | ascii_):
            with self.subTest(letter=letter):
                self.assertIn(letter, codes)
