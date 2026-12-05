"""difference() keeps the pixels of the accented letter that the plain one
lacks: the accent alone.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_difference_keeps_only_the_accent.py
"""
import unittest

import load_font
from load_font import font, glyph, inked


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class DifferenceKeepsOnlyTheAccentTest(unittest.TestCase):

    def test_difference_keeps_only_the_accent(self):
        plain = glyph((4, 8, 8, 14))
        accented = glyph((4, 8, 8, 14), (6, 5, 7, 5))
        self.assertEqual(inked(font.difference(accented, plain)), {(6, 5), (7, 5)})
