"""The projects of scripts/: <theme>-<name>/<name>.py with a <name>()
function that builds a scene in Blender, a sprite sheet (exported as
<theme>-<name>.png) or, when the script declares EXPORT = "glb", a model
(<theme>-<name>.glb). Read from the files only: nothing here needs bpy."""
import re
import sys
from pathlib import Path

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


def export(project):
    """"glb" or "png", as project.sh decides it."""
    glb = re.search(r'^EXPORT = "glb"', source(project).read_text(), re.MULTILINE)
    return "glb" if glb else "png"


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
