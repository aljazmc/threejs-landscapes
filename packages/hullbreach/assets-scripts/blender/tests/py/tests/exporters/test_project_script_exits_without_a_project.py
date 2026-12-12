"""Every exporter's project_script() stops with its usage when no project is
named, nothing after "--" or no "--" at all.

Run: python3 -m unittest discover tests/py -p test_project_script_exits_without_a_project.py
"""
import sys
import unittest
from unittest import mock

import scripts


class ProjectScriptExitsWithoutAProjectTest(unittest.TestCase):

    def test_project_script_exits_without_a_project(self):
        for exporter in scripts.exporters():
            for argv in (["blender", "-b", "-P", "x.py"], ["blender", "-b", "-P", "x.py", "--"]):
                with self.subTest(exporter=exporter.name, argv=argv), \
                        mock.patch.object(sys, "argv", argv), \
                        self.assertRaises(SystemExit) as stop:
                    scripts.function(exporter, "project_script")()
                self.assertIn("usage:", str(stop.exception.code))
