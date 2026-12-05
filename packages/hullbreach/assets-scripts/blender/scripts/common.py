"""Finds the package whose assets are built and the project to build.

The package is three directories up from assets-scripts/blender/scripts/, which
holds the export scripts, the theme modules (shooter.py, aliens.py,
shipmap.py) and the projects, and comes first on the module path.
"""

import importlib
import os
import sys

scripts_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(scripts_dir)))
sys.path.insert(0, scripts_dir)


def load_project(target):
    """Build the scene of the project passed after "--" and return what its
    function returned (a Sheet, or None for a model) with the output path (without
    extension) inside the package-level target directory.

    A project assets-scripts/blender/scripts/<theme>-<name>/ must provide <name>.py with a <name>()
    function, e.g. assets-scripts/blender/scripts/shooter-pod/pod.py:pod().
    """
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not args:
        sys.exit("usage: blender -b -P <script> -- <project>")

    project = args[0]
    project_dir = os.path.join(scripts_dir, project)
    if not os.path.isdir(project_dir):
        sys.exit(f"project not found: {project_dir}")

    name = project.rsplit("-", 1)[-1]
    sys.path.insert(0, project_dir)
    result = getattr(importlib.import_module(name), name)()

    target_dir = os.path.join(root_dir, target)
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, project)
