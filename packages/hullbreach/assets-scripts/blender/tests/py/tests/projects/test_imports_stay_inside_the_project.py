"""A project imports only the standard library, Blender's modules, numpy
and the shared scripts (shooter, aliens...) or modules of its own folder,
never another project's, which load_project() does not put on the path.

Run: python3 -m unittest discover tests/py -p test_imports_stay_inside_the_project.py
"""
import ast
import sys
import unittest

import projects

SHARED = {p.stem for p in projects.SCRIPTS.glob("*.py")}
BLENDER = {"bpy", "bmesh", "mathutils", "bpy_extras", "numpy"}


class ImportsStayInsideTheProjectTest(unittest.TestCase):

    def test_imports_stay_inside_the_project(self):
        for project in projects.projects():
            own = {p.stem for p in (projects.SCRIPTS / project).glob("*.py")}
            allowed = SHARED | own | BLENDER | set(sys.stdlib_module_names)
            for path in (projects.SCRIPTS / project).glob("*.py"):
                for node in ast.walk(ast.parse(path.read_text(), str(path))):
                    names = []
                    if isinstance(node, ast.Import):
                        names = [alias.name for alias in node.names]
                    elif isinstance(node, ast.ImportFrom):
                        names = [node.module or ""]
                    for name in names:
                        with self.subTest(file=f"{project}/{path.name}", module=name):
                            self.assertIn(name.split(".")[0], allowed)
