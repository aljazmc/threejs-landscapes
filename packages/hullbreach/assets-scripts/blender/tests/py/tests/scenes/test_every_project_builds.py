"""Every project builds in Blender's factory startup file through
common.load_project(), as exportpng.py and exportglb.py run it.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_every_project_builds.py
"""
import unittest

import blender
import projects


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class EveryProjectBuildsTest(unittest.TestCase):

    def test_every_project_builds(self):
        results = blender.probed()
        for project in projects.projects():
            with self.subTest(project=project):
                self.assertIn(project, results)
                self.assertNotIn("error", results[project], results[project].get("error"))
