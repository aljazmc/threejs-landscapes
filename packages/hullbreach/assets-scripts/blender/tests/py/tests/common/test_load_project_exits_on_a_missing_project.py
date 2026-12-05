"""load_project() stops with a message naming the folder when the project
does not exist, and creates nothing.

Run: python3 -m unittest discover tests/py -p test_load_project_exits_on_a_missing_project.py
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from load_common import common


class LoadProjectExitsOnAMissingProjectTest(unittest.TestCase):

    def test_load_project_exits_on_a_missing_project(self):
        with tempfile.TemporaryDirectory() as root:
            with mock.patch.multiple(common, scripts_dir=root, root_dir=root), \
                    mock.patch.object(sys, "argv", ["blender", "--", "test-nosuch"]), \
                    self.assertRaises(SystemExit) as stop:
                common.load_project("out")
            self.assertIn("project not found", str(stop.exception.code))
            self.assertIn("test-nosuch", str(stop.exception.code))
            self.assertFalse(Path(root, "out").exists())
