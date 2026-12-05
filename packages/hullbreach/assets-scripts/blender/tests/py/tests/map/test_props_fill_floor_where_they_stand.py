"""A prop's box of blocked cells lies on floor, doorways left free, and
holds the prop's centre; its angle is one of the four directions.

Run: python3 -m unittest discover tests/py -p test_props_fill_floor_where_they_stand.py
"""
import unittest

import map_file

shipmap = map_file.shipmap


class PropsFillFloorWhereTheyStandTest(unittest.TestCase):

    def test_props_fill_floor_where_they_stand(self):
        level = map_file.level()
        for model, x, y, angle, box in level["props"]:
            with self.subTest(prop=f"{model} {x:g} {y:g}"):
                self.assertIn(angle, (0, 90, 180, 270))
                if box is None:
                    self.assertIn(map_file.cell(level, x, y), shipmap.FLOORS)
                    continue
                x0, y0, x1, y1 = box
                self.assertTrue(x0 <= x1 and y0 <= y1)
                self.assertTrue(x0 <= x <= x1 + 1 and y0 <= y <= y1 + 1, "centre outside its box")
                for cx in range(x0, x1 + 1):
                    for cy in range(y0, y1 + 1):
                        char = map_file.cell(level, cx, cy)
                        self.assertIn(char, shipmap.FLOORS.replace(map_file.DOOR, ""), f"({cx}, {cy})")
