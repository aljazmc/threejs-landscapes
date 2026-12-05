"""Every added letter's rectangle in the atlas holds ink, more of it than
its base letter, the accent or the stroke.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_added_glyphs_have_ink.py
"""
import unittest

import font_file
import load_font

BASE = str.maketrans("ćńśźčšžżąęłĆŃŚŹČŠŽŻĄĘŁ", "cnszcszzaelCNSZCSZZAEL")


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class AddedGlyphsHaveInkTest(unittest.TestCase):

    def test_added_glyphs_have_ink(self):
        from PIL import Image
        atlas = Image.open(font_file.FONT.with_suffix(".png")).convert("RGBA")
        rect = {g["code"]: g["rect"] for g in font_file.glyphs()}

        def ink(code):
            x, y, w, h = rect[code]
            return len(load_font.inked(atlas.crop((x, y, x + w, y + h))))

        for letter in font_file.ADDED:
            with self.subTest(letter=letter):
                self.assertGreater(ink(letter), ink(letter.translate(BASE)))
