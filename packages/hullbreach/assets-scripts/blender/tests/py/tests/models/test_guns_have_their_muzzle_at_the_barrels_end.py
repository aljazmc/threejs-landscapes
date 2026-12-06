"""Each gun's "Muzzle" empty, where the game starts its beams and grenades,
is at the front end of its barrel (-Y, within 3 cm of the model's front),
on the barrel's line, and the origin, the grip the commando holds, is
behind it within the gun.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_guns_have_their_muzzle_at_the_barrels_end.py
"""
import unittest

import blender

GUNS = ["shooter-laser", "shooter-launcher", "shooter-railgun"]


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class GunsHaveTheirMuzzleAtTheBarrelsEndTest(unittest.TestCase):

    def test_guns_have_their_muzzle_at_the_barrels_end(self):
        for gun in GUNS:
            model = blender.probed()[gun]
            with self.subTest(gun=gun):
                self.assertIn("Muzzle", model["empties"])
                x, y, _ = model["empties"]["Muzzle"]
                front = min(m["min"][1] for m in model["meshes"])
                back = max(m["max"][1] for m in model["meshes"])
                self.assertAlmostEqual(y, front, delta=0.03)
                self.assertAlmostEqual(x, 0, delta=0.01)
                self.assertLess(front, 0)
                self.assertGreater(back, 0)
