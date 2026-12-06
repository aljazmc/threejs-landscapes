"""The commandos' three guns, the laser gun, the grenade launcher and the
rail gun, are alike in length, from 0.6 to 1 m, none a third longer than
another, so whichever is in hand fills the view alike and the icons,
rendered at one scale, fit their 112 pixel cells.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_guns_are_alike_in_size.py
"""
import unittest

import blender

GUNS = ["shooter-laser", "shooter-launcher", "shooter-railgun"]


def length(model):
    """The model's extent along Y, its barrel's axis (m)."""
    return (max(m["max"][1] for m in model["meshes"])
            - min(m["min"][1] for m in model["meshes"]))


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class GunsAreAlikeInSizeTest(unittest.TestCase):

    def test_guns_are_alike_in_size(self):
        lengths = {gun: length(blender.probed()[gun]) for gun in GUNS}
        for gun, value in lengths.items():
            with self.subTest(gun=gun):
                self.assertGreater(value, 0.6)
                self.assertLess(value, 1.0)
        self.assertLess(max(lengths.values()) / min(lengths.values()), 4 / 3, lengths)
