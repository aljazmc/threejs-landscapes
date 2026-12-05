"""Every glyph's rectangle lies inside the .png atlas, and its offset keeps
it in a line of the font's height.

Run: python3 -m unittest discover tests/py -p test_glyphs_lie_inside_the_atlas.py
"""
import unittest

import font_file


class GlyphsLieInsideTheAtlasTest(unittest.TestCase):

    def test_glyphs_lie_inside_the_atlas(self):
        width, height = font_file.atlas_size()
        for glyph in font_file.glyphs():
            x, y, w, h = glyph["rect"]
            dx, dy = glyph["offset"]
            with self.subTest(letter=glyph["code"]):
                self.assertTrue(0 <= x and x + w <= width and 0 <= y and y + h <= height)
                self.assertGreater(glyph["width"], 0)
                self.assertTrue(0 <= dy and dy + h <= 16)
                self.assertGreaterEqual(dx, 0)
