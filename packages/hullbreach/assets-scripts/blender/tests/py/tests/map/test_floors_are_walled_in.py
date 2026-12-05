"""No floor touches the outside: the neighbours of every floor cell are
floors, walls or windows, and no floor lies on the edge of the grid. A
doorway sits in a wall, between two floors.

Run: python3 -m unittest discover tests/py -p test_floors_are_walled_in.py
"""
import unittest

import map_file

shipmap = map_file.shipmap


class FloorsAreWalledInTest(unittest.TestCase):

    def test_floors_are_walled_in(self):
        grid = map_file.level()["grid"]
        for y, row in enumerate(grid):
            for x, char in enumerate(row):
                if char not in shipmap.FLOORS:
                    continue
                with self.subTest(x=x, y=y):
                    self.assertTrue(0 < x < shipmap.WIDTH - 1 and 0 < y < shipmap.HEIGHT - 1)
                    around = [grid[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                    self.assertNotIn(" ", around)
                    if char == map_file.DOOR:
                        across = (around[0], around[1]), (around[2], around[3])
                        self.assertTrue(any(a in shipmap.FLOORS and b in shipmap.FLOORS for a, b in across))
