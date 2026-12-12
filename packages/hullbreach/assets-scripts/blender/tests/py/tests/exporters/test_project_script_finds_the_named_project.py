"""Every exporter's project_script() returns the script of the project named
after "--": <name>.py in its folder beside the exporter.

Run: python3 -m unittest discover tests/py -p test_project_script_finds_the_named_project.py
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import scripts


class ProjectScriptFindsTheNamedProjectTest(unittest.TestCase):

    def test_project_script_finds_the_named_project(self):
        self.assertTrue(scripts.exporters())
        for exporter in scripts.exporters():
            with self.subTest(exporter=exporter.name), tempfile.TemporaryDirectory() as root:
                script = Path(root, "test-thing00", "thing00.py")
                script.parent.mkdir()
                script.touch()
                project_script = scripts.function(exporter, "project_script", Path(root, exporter.name))
                with mock.patch.object(sys, "argv", ["blender", "-b", "-P", "x.py", "--", "test-thing00"]):
                    self.assertEqual(project_script(), str(script))
