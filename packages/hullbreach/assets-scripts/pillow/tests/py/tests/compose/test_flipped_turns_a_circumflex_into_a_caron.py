"""flipped() turns a mark upside down where it stands: a circumflex (^)
becomes a caron (v) in the same box.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_flipped_turns_a_circumflex_into_a_caron.py
"""
import unittest

import load_font
from load_font import font, glyph, inked


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class FlippedTurnsACircumflexIntoACaronTest(unittest.TestCase):

    def test_flipped_turns_a_circumflex_into_a_caron(self):
        circumflex = glyph((6, 3, 6, 3), (5, 4, 5, 4), (7, 4, 7, 4))
        caron = font.flipped(circumflex)
        self.assertEqual(inked(caron), {(5, 3), (7, 3), (6, 4)})
        self.assertEqual(font.ink_box(caron), font.ink_box(circumflex))
