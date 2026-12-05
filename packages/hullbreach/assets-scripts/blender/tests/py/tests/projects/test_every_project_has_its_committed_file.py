"""Every project has its committed src/res/<theme>-<name>.png or .glb, the
one project.sh exports, and not the other.

Run: python3 -m unittest discover tests/py -p test_every_project_has_its_committed_file.py
"""
import unittest

import projects


class EveryProjectHasItsCommittedFileTest(unittest.TestCase):

    def test_every_project_has_its_committed_file(self):
        for project in projects.projects():
            with self.subTest(project=project):
                kind = projects.export(project)
                other = "png" if kind == "glb" else "glb"
                self.assertTrue((projects.RES / f"{project}.{kind}").is_file(),
                                f"src/res/{project}.{kind} is missing: ./project.sh graphics")
                self.assertFalse((projects.RES / f"{project}.{other}").exists())
