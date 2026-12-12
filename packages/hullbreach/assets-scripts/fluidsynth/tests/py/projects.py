"""The projects of scripts/: <theme>-<name>/<name>.py with a <name>()
function returning samples (a sound effect) or a Song (music), and the
package they write into. build() imports numpy through the scripts, so the
tests that call it skip themselves with skip_reason()."""
import ast
import runpy
import sys
import types
from pathlib import Path

try:
    import numpy
except ImportError:
    numpy = None

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
PACKAGE = SCRIPTS.parents[2]
RES = PACKAGE / "src" / "res"
THEME = "shooter"


def projects():
    """The project folders, sorted."""
    return sorted(p.name for p in SCRIPTS.iterdir()
                  if p.is_dir() and p.name.startswith(THEME + "-"))


def name(project):
    """The module and function of a project: the part after its last hyphen."""
    return project.rsplit("-", 1)[-1]


def source(project):
    return SCRIPTS / project / (name(project) + ".py")


_scripts = {}


def script(project):
    """The names a project's script defines, run once per test run."""
    if project not in _scripts:
        _scripts[project] = runpy.run_path(str(source(project)))
    return _scripts[project]


class Helpers:
    """The functions and constants the projects carry copies of, each from
    the first project that has it: the copies are alike
    (test_copies_of_a_function_are_alike.py)."""

    def __getattr__(self, name):
        for project in projects():
            if name in script(project):
                return script(project)[name]
        raise AttributeError(f"no project has {name}")


helpers = Helpers()


def exporter():
    """export.py's imports, constants and functions, without its last lines,
    which export a project."""
    path = SCRIPTS / "export.py"
    tree = ast.parse(path.read_text(), str(path))
    kept = [node for node in tree.body
            if isinstance(node, (ast.Import, ast.FunctionDef))
            or (isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant))]
    module = types.ModuleType("export")
    exec(compile(ast.Module(kept, []), str(path), "exec"), module.__dict__)
    return module


_built = {}


def build(project):
    """What the project's function returns, once per test run."""
    if project not in _built:
        _built[project] = script(project)[name(project)]()
    return _built[project]


def is_song(result):
    """Every project of music has its own copy of the class Song."""
    return type(result).__name__ == "Song"


def skip_reason():
    return None if numpy is not None else "needs numpy"


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
