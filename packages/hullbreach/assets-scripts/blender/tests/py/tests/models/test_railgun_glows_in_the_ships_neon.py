"""The rail gun is made of the ship's own materials (ship_materials() of
shooter.py), lit by its magenta neon, the color of its beam in the game,
with cyan sights like the laser gun's, and its body and plates of its own,
like the other guns.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_railgun_glows_in_the_ships_neon.py
"""
import unittest

import blender


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class RailgunGlowsInTheShipsNeonTest(unittest.TestCase):

    def test_railgun_glows_in_the_ships_neon(self):
        names = {name for mesh in blender.probed()["shooter-railgun"]["meshes"]
                 for name in mesh["material_names"]}
        self.assertLessEqual({"Neon Magenta", "Neon Cyan", "Rail Body", "Rail Plate"}, names)
        neon = {name for name in names if name.startswith("Neon")}
        self.assertLessEqual(neon, {"Neon Magenta", "Neon Cyan", "Neon White"})
