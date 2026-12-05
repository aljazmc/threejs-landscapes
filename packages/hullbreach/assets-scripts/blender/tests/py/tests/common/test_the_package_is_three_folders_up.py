"""root_dir is the package the assets are written into: the folder holding
assets-scripts/, with src/res in it.

Run: python3 -m unittest discover tests/py -p test_the_package_is_three_folders_up.py
"""
import unittest
from pathlib import Path

from load_common import SCRIPTS, common


class ThePackageIsThreeFoldersUpTest(unittest.TestCase):

    def test_the_package_is_three_folders_up(self):
        root = Path(common.root_dir)
        self.assertEqual(root, SCRIPTS.parents[2])
        self.assertTrue((root / "assets-scripts").is_dir())
        self.assertTrue((root / "src" / "res").is_dir())
