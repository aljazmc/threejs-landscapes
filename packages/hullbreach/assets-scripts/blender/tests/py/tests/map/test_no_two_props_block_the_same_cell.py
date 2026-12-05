"""No two props block the same cell, so no model stands inside another.

A known failure: the escape pod in the engine room's stern corner
("pod 5.5 19") blocks (5, 18), which the turbine next to it blocks too.
When the layout is fixed this test passes unexpectedly, which fails the
run: remove the expectedFailure then.

Run: python3 -m unittest discover tests/py -p test_no_two_props_block_the_same_cell.py
"""
import unittest

import map_file


class NoTwoPropsBlockTheSameCellTest(unittest.TestCase):

    @unittest.expectedFailure
    def test_no_two_props_block_the_same_cell(self):
        taken = {}
        for index, (model, x, y, _, box) in enumerate(map_file.level()["props"]):
            if box is None:
                continue
            x0, y0, x1, y1 = box
            for cell in ((cx, cy) for cx in range(x0, x1 + 1) for cy in range(y0, y1 + 1)):
                self.assertNotIn(cell, taken, f"{model} {x:g} {y:g} blocks {cell}, as {taken.get(cell)} does")
                taken[cell] = f"{model} #{index}"
