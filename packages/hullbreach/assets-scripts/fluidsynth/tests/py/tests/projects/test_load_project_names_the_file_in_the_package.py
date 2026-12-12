"""Every project's load_project() calls its <name>() and returns the result
with the output path, <package>/<target>/<project>, making the target
folder: the package is the folder that holds assets-scripts/.

Run: python3 -m unittest discover tests/py -p test_load_project_names_the_file_in_the_package.py
"""
import tempfile
import unittest
from pathlib import Path

import projects
import scripts


class LoadProjectNamesTheFileInThePackageTest(unittest.TestCase):

    def test_load_project_names_the_file_in_the_package(self):
        self.assertTrue((projects.PACKAGE / "src" / "res").is_dir())
        for project in projects.projects():
            with self.subTest(project=project), tempfile.TemporaryDirectory() as root:
                source = projects.source(project)
                load_project = scripts.function(
                    source, "load_project", Path(root, source.relative_to(projects.PACKAGE)),
                    **{projects.name(project): lambda: "built"})
                self.assertEqual(load_project("src/res"), ("built", str(Path(root, "src/res", project))))
                self.assertTrue(Path(root, "src/res").is_dir())
