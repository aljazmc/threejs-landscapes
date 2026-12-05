"""src/res/<theme>-map.txt is what exportmap.py writes from layout() now: a
layout changed without ./project.sh graphics fails here. exportmap.py runs
on plain Python, into a copy of the package's folders.

Run: python3 -m unittest discover tests/py -p test_the_committed_map_is_what_layout_writes.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import projects


class TheCommittedMapIsWhatLayoutWritesTest(unittest.TestCase):

    def test_the_committed_map_is_what_layout_writes(self):
        with tempfile.TemporaryDirectory() as root:
            scripts = Path(root, "assets-scripts", "blender", "scripts")
            shutil.copytree(projects.SCRIPTS, scripts, ignore=shutil.ignore_patterns("shooter-*", "__pycache__"))
            subprocess.run([sys.executable, "-I", str(scripts / "exportmap.py"), "shipmap", projects.THEME],
                           check=True)
            written = Path(root, "src", "res", projects.THEME + "-map.txt").read_text()
        committed = (projects.RES / (projects.THEME + "-map.txt")).read_text()
        self.assertEqual(written, committed, "src/res/shooter-map.txt is out of date: ./project.sh graphics")
