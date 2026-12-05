"""scripts/ has projects of both kinds: sprite sheets and models.

Run: python3 -m unittest discover tests/py -p test_there_are_projects.py
"""
import unittest

import projects


class ThereAreProjectsTest(unittest.TestCase):

    def test_there_are_projects(self):
        kinds = {projects.export(p) for p in projects.projects()}
        self.assertEqual(kinds, {"glb", "png"})
