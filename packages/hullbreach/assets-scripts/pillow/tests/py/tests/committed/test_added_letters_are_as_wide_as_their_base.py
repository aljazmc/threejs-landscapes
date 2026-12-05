"""An added letter advances the cursor as far as the letter it is built on
(č as c), but ł, whose stroke reaches past the narrow l, one pixel more.

Run: python3 -m unittest discover tests/py -p test_added_letters_are_as_wide_as_their_base.py
"""
import unittest

import font_file

BASE = str.maketrans("ćńśźčšžżąęłĆŃŚŹČŠŽŻĄĘŁ", "cnszcszzaelCNSZCSZZAEL")


class AddedLettersAreAsWideAsTheirBaseTest(unittest.TestCase):

    def test_added_letters_are_as_wide_as_their_base(self):
        width = {g["code"]: g["width"] for g in font_file.glyphs()}
        for letter in font_file.ADDED:
            base = letter.translate(BASE)
            with self.subTest(letter=letter):
                self.assertEqual(width[letter], width[base] + (1 if letter == "ł" else 0))
