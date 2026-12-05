"""load_project() imports <name>.py from the project folder named after
"--", calls <name>() and returns its result with the output path,
<package>/<target>/<project>, making the target folder.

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
            (scripts / "test-cube00").mkdir(parents=True)
            (scripts / "test-cube00" / "cube00.py").write_text("def cube00():\n    return 'built'\n")
            with mock.patch.multiple(common, scripts_dir=str(scripts), root_dir=root), \
                    mock.patch.dict(sys.modules), \
                    mock.patch.object(sys, "path", list(sys.path)), \
                    mock.patch.object(sys, "argv", ["blender", "-b", "-P", "x.py", "--", "test-cube00"]):
                result, output = common.load_project("src/res")
            self.assertEqual(result, "built")
            self.assertEqual(output, os.path.join(root, "src/res", "test-cube00"))
            self.assertTrue(Path(root, "src/res").is_dir())
