"""load_project() stops with its usage when no project is named.

Run: python3 -m unittest discover tests/py -p test_load_project_exits_without_a_project.py
"""
import sys
import unittest
from unittest import mock

from load_common import common


class LoadProjectExitsWithoutAProjectTest(unittest.TestCase):

    def test_load_project_exits_without_a_project(self):
        with mock.patch.object(sys, "argv", ["export.py"]), self.assertRaises(SystemExit) as stop:
            common.load_project("out")
        self.assertIn("usage:", str(stop.exception.code))
