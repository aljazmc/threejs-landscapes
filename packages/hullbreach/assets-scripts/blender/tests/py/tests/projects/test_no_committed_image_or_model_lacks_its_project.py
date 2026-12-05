"""Every PNG and GLB of src/res comes from a project here (the font's atlas
from the Pillow script), so none is left behind by a removed project.

Run: python3 -m unittest discover tests/py -p test_no_committed_image_or_model_lacks_its_project.py
"""
import unittest

import projects

ELSEWHERE = {f"{projects.THEME}-font.png"}


class NoCommittedImageOrModelLacksItsProjectTest(unittest.TestCase):

    def test_no_committed_image_or_model_lacks_its_project(self):
        known = set(projects.projects())
        for path in sorted([*projects.RES.glob("*.png"), *projects.RES.glob("*.glb")]):
            if path.name in ELSEWHERE:
                continue
            with self.subTest(file=path.name):
                self.assertIn(path.stem, known)
