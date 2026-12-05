"""Every model has meshes, and each has faces, a material, finite
coordinates and passes mesh.validate(), so export_glb() has something
sound to bake and export.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_models_have_valid_meshes.py
"""
import unittest

import blender


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class ModelsHaveValidMeshesTest(unittest.TestCase):

    def test_models_have_valid_meshes(self):
        models = {p: r for p, r in blender.probed().items() if r.get("kind") == "model"}
        self.assertTrue(models)
        for project, model in models.items():
            with self.subTest(project=project):
                self.assertTrue(model["meshes"], "no meshes")
                for mesh in model["meshes"]:
                    self.assertGreater(mesh["faces"], 0, f"{mesh['name']} has no faces")
                    self.assertGreater(mesh["materials"], 0, f"{mesh['name']} has no material")
                    self.assertEqual(mesh["not_finite"], 0, f"{mesh['name']} has NaN or inf coordinates")
                    self.assertFalse(mesh["invalid"], f"{mesh['name']} fails mesh.validate()")
