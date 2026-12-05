"""ogonek() mirrors the cedilla and hangs it from the bottom row of the
letter, ending at its right edge.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_ogonek_hangs_under_the_right_end.py
"""
import unittest

import load_font
from load_font import font, glyph, inked


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class OgonekHangsUnderTheRightEndTest(unittest.TestCase):

    def test_ogonek_hangs_under_the_right_end(self):
        base = glyph((4, 8, 8, 14))
        cedilla = glyph((6, 15, 6, 15), (7, 16, 7, 16))  # down and to the right
        mark = inked(font.ogonek(cedilla, base))
        self.assertEqual(mark, {(8, 14), (7, 15)})
        self.assertEqual(max(x for x, _ in mark), 8)
