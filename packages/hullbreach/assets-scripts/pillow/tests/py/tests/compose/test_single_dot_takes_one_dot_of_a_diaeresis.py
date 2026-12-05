"""single_dot() takes the left dot of a diaeresis and centres it between
where the two were: the dot of ż.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_single_dot_takes_one_dot_of_a_diaeresis.py
"""
import unittest

import load_font
from load_font import font, glyph, inked


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class SingleDotTakesOneDotOfADiaeresisTest(unittest.TestCase):

    def test_single_dot_takes_one_dot_of_a_diaeresis(self):
        diaeresis = glyph((4, 5, 4, 5), (8, 5, 8, 5))
        self.assertEqual(inked(font.single_dot(diaeresis)), {(6, 5)})
