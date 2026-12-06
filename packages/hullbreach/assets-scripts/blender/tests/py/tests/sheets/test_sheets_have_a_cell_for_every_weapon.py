"""The HUD's sheets, res/shooter-icons.png (112x56 cells) and
res/shooter-crosshair.png (128x128 cells), have a cell for the icon index
of every weapon in src/game/commando.ts, one row of them, and nothing
beyond the last.

Run: python3 -m unittest discover tests/py -p test_sheets_have_a_cell_for_every_weapon.py
"""
import re
import struct
import unittest

import projects

COMMANDO = projects.PACKAGE / "src" / "game" / "commando.ts"


def size(name):
    """The width and height of a committed PNG, from its header."""
    with open(projects.PACKAGE / "src" / "res" / name, "rb") as png:
        return struct.unpack(">II", png.read(24)[16:24])


class SheetsHaveACellForEveryWeaponTest(unittest.TestCase):

    def test_sheets_have_a_cell_for_every_weapon(self):
        icons = {int(i) for i in re.findall(r"^\s*icon: (\d+),$", COMMANDO.read_text(), re.M)}
        self.assertEqual(icons, set(range(len(icons))))
        self.assertGreaterEqual(len(icons), 3)
        for name, cell in (("shooter-icons.png", (112, 56)), ("shooter-crosshair.png", (128, 128))):
            with self.subTest(sheet=name):
                self.assertEqual(size(name), (cell[0] * len(icons), cell[1]))
