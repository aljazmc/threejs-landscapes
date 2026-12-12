"""Every exporter's project_script() stops with a message naming the folder
when the project does not exist.

Run: python3 -m unittest discover tests/py -p test_project_script_exits_on_a_missing_project.py
"""
import sys
import unittest
from unittest import mock

import scripts


class ProjectScriptExitsOnAMissingProjectTest(unittest.TestCase):

    def test_project_script_exits_on_a_missing_project(self):
        for exporter in scripts.exporters():
            with self.subTest(exporter=exporter.name), \
                    mock.patch.object(sys, "argv", ["blender", "-b", "-P", "x.py", "--", "test-nosuch"]), \
                    self.assertRaises(SystemExit) as stop:
                scripts.function(exporter, "project_script")()
            self.assertIn("project not found", str(stop.exception.code))
            self.assertIn("test-nosuch", str(stop.exception.code))
