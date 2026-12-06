"""Every model keeps to a triangle budget, so the ship with its props, ten
aliens and a gun in hand draws smoothly on phones: a gun, always in view,
at most 1500, an alien at most 3000, a prop at most 4000.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_models_keep_to_a_triangle_budget.py
"""
import unittest

import blender

GUNS = {"shooter-laser", "shooter-launcher", "shooter-railgun", "shooter-grenade"}
ALIENS = {"shooter-" + name for name in ("stalker", "brute", "crawler", "mantis", "arachnid",
                                         "raptor", "squid", "scorpion", "ghoul", "cyclops")}


def budget(project):
    if project in GUNS:
        return 1500
    return 3000 if project in ALIENS else 4000


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class ModelsKeepToATriangleBudgetTest(unittest.TestCase):

    def test_models_keep_to_a_triangle_budget(self):
        models = {p: r for p, r in blender.probed().items() if r.get("kind") == "model"}
        self.assertTrue(ALIENS <= set(models))
        for project, model in models.items():
            with self.subTest(project=project):
                triangles = sum(mesh["triangles"] for mesh in model["meshes"])
                self.assertLessEqual(triangles, budget(project))
