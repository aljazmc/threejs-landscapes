"""scripts/ has projects, <theme>-<name> folders.

Run: python3 -m unittest discover tests/py -p test_there_are_projects.py
"""
import unittest

import projects


class ThereAreProjectsTest(unittest.TestCase):

    def test_there_are_projects(self):
        self.assertTrue(projects.projects())
