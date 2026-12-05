"""The grid has HEIGHT rows of WIDTH cells, and no line after it is a row.

Run: python3 -m unittest discover tests/py -p test_rows_have_the_width_and_height.py
"""
import unittest

import map_file

shipmap = map_file.shipmap


class RowsHaveTheWidthAndHeightTest(unittest.TestCase):

    def test_rows_have_the_width_and_height(self):
        level = map_file.level()
        self.assertEqual(len(level["grid"]), shipmap.HEIGHT)
        for y, row in enumerate(level["grid"]):
            self.assertEqual(len(row), shipmap.WIDTH, f"row {y}")
