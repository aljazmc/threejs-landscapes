"""load_project() imports <name>.py from the project folder named first on
the command line, calls <name>() and returns its result with the output
path, <package>/<target>/<project>, making the target folder.

Run: python3 -m unittest discover tests/py -p test_load_project_builds_the_named_project.py
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from load_common import common


class LoadProjectBuildsTheNamedProjectTest(unittest.TestCase):

    def test_load_project_builds_the_named_project(self):
        with tempfile.TemporaryDirectory() as root:
            scripts = Path(root, "scripts")
            (scripts / "test-beep00").mkdir(parents=True)
            (scripts / "test-beep00" / "beep00.py").write_text("def beep00():\n    return 'beeped'\n")
            with mock.patch.multiple(common, scripts_dir=str(scripts), root_dir=root), \
                    mock.patch.dict(sys.modules), \
                    mock.patch.object(sys, "path", list(sys.path)), \
                    mock.patch.object(sys, "argv", ["export.py", "test-beep00", "wav"]):
                result, output = common.load_project("out/res")
            self.assertEqual(result, "beeped")
            self.assertEqual(output, os.path.join(root, "out/res", "test-beep00"))
            self.assertTrue(Path(root, "out/res").is_dir())
