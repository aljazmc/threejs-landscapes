"""centered() moves an accent, taken from above the model letter, over the
middle of another, wider or narrower, letter, at the same height.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_centered_moves_the_accent_over_the_letter.py
"""
import unittest

import load_font
from load_font import font, glyph, inked


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class CenteredMovesTheAccentOverTheLetterTest(unittest.TestCase):

    def test_centered_moves_the_accent_over_the_letter(self):
        model = glyph((4, 8, 8, 14))  # centre x 6
        accent = glyph((6, 5, 6, 5))
        narrow = glyph((10, 8, 10, 14))  # centre x 10
        self.assertEqual(inked(font.centered(accent, narrow, model)), {(10, 5)})
        self.assertEqual(inked(font.centered(accent, model, model)), {(6, 5)})
