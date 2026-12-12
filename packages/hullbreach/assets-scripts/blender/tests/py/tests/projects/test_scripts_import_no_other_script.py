"""Every script stands on its own: it imports only the standard library,
Blender's modules and numpy, never another script of scripts/, so changing one asset
can't change another.

Run: python3 -m unittest discover tests/py -p test_scripts_import_no_other_script.py
"""
import ast
import sys
import unittest

import projects
import scripts

ALLOWED = {"bpy", "bmesh", "mathutils", "numpy"} | set(sys.stdlib_module_names)


class ScriptsImportNoOtherScriptTest(unittest.TestCase):

    def test_scripts_import_no_other_script(self):
        for path in scripts.every():
            for node in ast.walk(ast.parse(path.read_text(), str(path))):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = ["." * node.level + (node.module or "")]
                for name in names:
                    with self.subTest(file=str(path.relative_to(projects.SCRIPTS)), module=name):
                        self.assertIn(name.split(".")[0], ALLOWED)
