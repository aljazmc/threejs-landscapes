"""Every cell is a wall, a window, a floor of FLOORS or outside (a space),
and every floor has its ceiling height.

Run: python3 -m unittest discover tests/py -p test_cells_are_known_characters.py
"""
import unittest

import map_file

shipmap = map_file.shipmap


class CellsAreKnownCharactersTest(unittest.TestCase):

    def test_cells_are_known_characters(self):
        known = set(map_file.WALLS + shipmap.FLOORS + " ")
        used = set("".join(map_file.level()["grid"]))
        self.assertLessEqual(used, known)
        self.assertEqual(set(shipmap.CEILING), set(shipmap.FLOORS))
