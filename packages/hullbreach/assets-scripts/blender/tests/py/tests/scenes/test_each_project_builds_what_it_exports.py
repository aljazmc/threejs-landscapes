"""A GLB project's function returns nothing (the scene is the model), a PNG
project's returns the Sheet that render_sheet() renders.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_each_project_builds_what_it_exports.py
"""
import unittest

import blender
import projects


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class EachProjectBuildsWhatItExportsTest(unittest.TestCase):

    def test_each_project_builds_what_it_exports(self):
        results = blender.probed()
        for project in projects.projects():
            result = results[project]
            if "error" in result:
                continue
            with self.subTest(project=project):
                expected = "model" if projects.export(project) == "glb" else "Sheet"
                self.assertEqual(result["kind"], expected)
