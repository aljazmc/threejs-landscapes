"""Every project folder <theme>-<name> holds <name>.py defining <name>(),
which load_project() calls, and nothing else needs to be named alike.

Run: python3 -m unittest discover tests/py -p test_each_project_has_its_function.py
"""
import ast
import unittest

import projects


class EachProjectHasItsFunctionTest(unittest.TestCase):

    def test_each_project_has_its_function(self):
        for project in projects.projects():
            with self.subTest(project=project):
                source = projects.source(project)
                self.assertTrue(source.is_file(), f"{source} is missing")
                tree = ast.parse(source.read_text(), str(source))
                functions = [node.name for node in tree.body if isinstance(node, ast.FunctionDef)]
                self.assertIn(projects.name(project), functions)
