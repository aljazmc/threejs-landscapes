"""exportmap.py stops with its usage without exactly a module and a theme.

Run: python3 -m unittest discover tests/py -p test_exportmap_exits_with_its_usage.py
"""
import subprocess
import sys
import unittest

import projects


class ExportmapExitsWithItsUsageTest(unittest.TestCase):

    def test_exportmap_exits_with_its_usage(self):
        for args in ([], ["shipmap"], ["shipmap", "shooter", "more"]):
            with self.subTest(args=args):
                run = subprocess.run([sys.executable, "-I", str(projects.SCRIPTS / "exportmap.py"), *args],
                                     capture_output=True, text=True, check=False)
                self.assertEqual(run.returncode, 1)
                self.assertIn("usage: python3 exportmap.py <module> <theme>", run.stderr)
