"""load_project() stops with its usage when nothing follows "--", or there
is no "--" at all.

Run: python3 -m unittest discover tests/py -p test_load_project_exits_without_a_project.py
"""
import sys
import unittest
from unittest import mock

from load_common import common


class LoadProjectExitsWithoutAProjectTest(unittest.TestCase):

    def test_load_project_exits_without_a_project(self):
        for argv in (["blender", "-b", "-P", "x.py"], ["blender", "-b", "-P", "x.py", "--"]):
            with self.subTest(argv=argv), mock.patch.object(sys, "argv", argv), \
                    self.assertRaises(SystemExit) as stop:
                common.load_project("out")
            self.assertIn("usage:", str(stop.exception.code))
