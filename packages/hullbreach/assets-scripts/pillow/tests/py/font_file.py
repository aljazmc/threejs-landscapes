"""The committed font, src/res/<theme>-font.fnt and its .png atlas, read
without Pillow: the glyphs of the .fnt and the atlas size from the PNG
header."""
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
PACKAGE = SCRIPTS.parents[2]
FONT = PACKAGE / "src" / "res" / "shooter-font"
# what scripts/font.py adds to Pixel Operator
ADDED = "ćńśźčšžżąęł" + "ćńśźčšžżąęł".upper()


def glyphs():
    """[{"code", "width", "offset": (dx, dy), "rect": (x, y, w, h)}] in file order."""
    found = []
    for char in ET.parse(FONT.with_suffix(".fnt")).getroot().iter("Char"):
        found.append({"code": char.get("code"), "width": int(char.get("width")),
                      "offset": tuple(map(int, char.get("offset").split())),
                      "rect": tuple(map(int, char.get("rect").split()))})
    return found


def atlas_size():
    """(width, height) of the .png, from its IHDR chunk."""
    data = FONT.with_suffix(".png").read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
