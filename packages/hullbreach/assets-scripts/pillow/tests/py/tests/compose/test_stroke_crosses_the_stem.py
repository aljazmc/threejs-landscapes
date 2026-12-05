"""stroke() keeps the letter and draws a short slash, rising to the right,
across its stem at mid-height: l becomes ł.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_stroke_crosses_the_stem.py
"""
import unittest

import load_font
from load_font import font, glyph, inked


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class StrokeCrossesTheStemTest(unittest.TestCase):

    def test_stroke_crosses_the_stem(self):
        letter = glyph((6, 4, 6, 12))  # rows 4 to 12: taller than 8, so the middle is row 9
        stroked = inked(font.stroke(letter))
        self.assertEqual(stroked - inked(letter), {(5, 10), (7, 8), (8, 7)})
        self.assertLessEqual(inked(letter), stroked)
