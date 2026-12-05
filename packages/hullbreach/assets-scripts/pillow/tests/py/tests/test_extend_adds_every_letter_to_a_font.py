"""extend() writes <theme>-font.fnt and .png into the package's src/res: the
font it was given, its glyphs unchanged, and every added letter, packed
inside a taller atlas. Run on a test font of plain boxes, in a temporary
package.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_extend_adds_every_letter_to_a_font.py
"""
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

import font_file
import load_font
from load_font import font

LETTERS = "acenlszACENLSZ" + "áâäçÁÂÄ"


def test_font(folder):
    """A .fnt and .png of LETTERS: boxes, with marks over the accented ones."""
    from PIL import Image
    atlas = Image.new("RGBA", (128, 16))
    root = ET.Element("Font", size="12", family="Test", height="16")
    for index, letter in enumerate(LETTERS):
        upper = letter.isupper()
        top = 3 if upper else 6
        boxes = [(0, top, 4, 12)]
        if letter in "áÁ":
            boxes.append((2, top - 2, 2, top - 2))
        if letter in "âÂ":
            boxes += [(1, top - 1, 1, top - 1), (2, top - 2, 2, top - 2), (3, top - 1, 3, top - 1)]
        if letter in "äÄ":
            boxes += [(1, top - 2, 1, top - 2), (3, top - 2, 3, top - 2)]
        if letter == "ç":
            boxes += [(2, 13, 2, 13), (3, 14, 3, 14)]
        x0 = 1 + index * 6
        for bx0, by0, bx1, by1 in boxes:
            for y in range(by0, by1 + 1):
                for x in range(bx0, bx1 + 1):
                    atlas.putpixel((x0 + x, y), (255, 255, 255, 255))
        ET.SubElement(root, "Char", width="6", offset="0 0", rect=f"{x0} 0 5 16", code=letter)
    ET.ElementTree(root).write(folder / "test.fnt", encoding="utf-8")
    atlas.save(folder / "test.png")
    return folder / "test.fnt"


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class ExtendAddsEveryLetterToAFontTest(unittest.TestCase):

    def test_extend_adds_every_letter_to_a_font(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "src" / "res").mkdir(parents=True)
            source = test_font(Path(root))
            with mock.patch.object(font, "root_dir", root):
                font.extend(str(source), "test")
            written = Path(root, "src", "res", "test-font")
            chars = list(ET.parse(written.with_suffix(".fnt")).getroot().iter("Char"))
            atlas = Image.open(written.with_suffix(".png"))
            self.assertEqual([c.get("code") for c in chars[:len(LETTERS)]], list(LETTERS))
            self.assertEqual({c.get("code") for c in chars[len(LETTERS):]}, set(font_file.ADDED))
            self.assertEqual(atlas.width, 128)
            self.assertGreater(atlas.height, 16)
            for char in chars[len(LETTERS):]:
                x, y, w, h = map(int, char.get("rect").split())
                with self.subTest(letter=char.get("code")):
                    self.assertTrue(y >= 16 and x + w <= atlas.width and y + h <= atlas.height)
                    self.assertTrue(load_font.inked(atlas.crop((x, y, x + w, y + h))))
