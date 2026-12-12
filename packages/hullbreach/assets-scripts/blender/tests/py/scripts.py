"""The scripts of scripts/ for the test_* files about them. They all stand on
their own, so the projects and the exporters carry copies of the functions
they share; and the exporters export as soon as they run, so function()
takes one function out of a script without running the rest."""
import ast
import os
import sys

import projects


def exporters():
    """The scripts that build the project named on their command line."""
    return [path for path in sorted(projects.SCRIPTS.glob("*.py"))
            if "project_script" in functions(path)]


def every():
    """Every script: the exporters, the layout and the projects' own."""
    return sorted([*projects.SCRIPTS.glob("*.py"), *projects.SCRIPTS.glob("*/*.py")])


def functions(path):
    """{name: syntax tree} of the functions and classes of a script."""
    return {node.name: node for node in ast.parse(path.read_text(), str(path)).body
            if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def function(path, name, file=None, **names):
    """A function of a script that needs only os, sys and the names given,
    as if the script were at file."""
    names = {"os": os, "sys": sys, "__file__": str(file or path), **names}
    exec(compile(ast.Module([functions(path)[name]], []), str(path), "exec"), names)
    return names[name]


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
