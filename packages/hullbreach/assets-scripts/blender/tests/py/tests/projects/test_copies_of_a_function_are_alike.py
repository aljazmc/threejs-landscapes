"""The scripts carry copies of the functions they share, and the copies are
the same everywhere: a fix made in one of them only fails here. In
load_project() the project's own function and the docstring differ.

Run: python3 -m unittest discover tests/py -p test_copies_of_a_function_are_alike.py
"""
import ast
import unittest

import projects
import scripts

# functions of two projects that only share their name
OWN = {"plate"}


def code(path, function):
    """The code of a function, without what load_project() has of its own."""
    if function.name == "load_project":
        return ast.unparse(function).replace(ast.get_docstring(function, clean=False), "") \
            .replace(f"{path.stem}()", "<name>()")
    return ast.unparse(function)


class CopiesOfAFunctionAreAlikeTest(unittest.TestCase):

    def test_copies_of_a_function_are_alike(self):
        first = {}
        for path in scripts.every():
            for name, function in scripts.functions(path).items():
                if name in OWN:
                    continue
                file = str(path.relative_to(projects.SCRIPTS))
                found = code(path, function)
                where, expected = first.setdefault(name, (file, found))
                with self.subTest(function=name, file=file, like=where):
                    self.assertEqual(found, expected)
