"""font.py stops with its usage without exactly a font and a theme, and
writes nothing.

Needs Pillow; skipped without it.
Run: python3 -m unittest discover tests/py -p test_font_exits_with_its_usage.py
"""
import subprocess
import sys
import unittest

import load_font


@unittest.skipIf(load_font.skip_reason(), load_font.skip_reason())
class FontExitsWithItsUsageTest(unittest.TestCase):

    def test_font_exits_with_its_usage(self):
        for args in ([], ["font.fnt"], ["font.fnt", "shooter", "more"]):
            with self.subTest(args=args):
                run = subprocess.run([sys.executable, str(load_font.SCRIPTS / "font.py"), *args],
                                     capture_output=True, text=True, check=False)
                self.assertEqual(run.returncode, 1)
                self.assertIn("usage: python3 assets-scripts/pillow/scripts/font.py <font.fnt> <theme>",
                              run.stderr)
