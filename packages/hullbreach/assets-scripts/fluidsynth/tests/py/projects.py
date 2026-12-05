"""The projects of scripts/: <theme>-<name>/<name>.py with a <name>()
function returning samples (a sound effect) or a Song (music), and the
package they write into. build() imports numpy through the scripts, so the
tests that call it skip themselves with skip_reason()."""
import importlib
import sys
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


def module(script):
    """A module of scripts/ (sound, song, common)."""
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    return importlib.import_module(script)


_built = {}


def build(project):
    """What the project's function returns, once per test run. Each project
    is imported from its own folder, so modules of two projects never meet."""
    if project not in _built:
        module("sound")
        sys.path.insert(0, str(SCRIPTS / project))
        try:
            imported = importlib.import_module(name(project))
            _built[project] = getattr(imported, name(project))()
        finally:
            sys.path.remove(str(SCRIPTS / project))
    return _built[project]


def is_song(result):
    return isinstance(result, module("song").Song)


def skip_reason():
    return None if numpy is not None else "needs numpy"


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
