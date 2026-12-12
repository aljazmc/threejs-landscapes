"""Saves the scene of a project to blend/<theme>-<name>.blend, to look at in
Blender."""

import os
import runpy
import sys

import bpy


def project_script():
    """The script of the project passed after "--", which builds it:
    scripts/<theme>-<name>/<name>.py."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not args:
        sys.exit("usage: blender -b -P <script> -- <project>")
    project = args[0]
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), project,
                          project.rsplit("-", 1)[-1] + ".py")
    if not os.path.isfile(script):
        sys.exit(f"project not found: {os.path.dirname(script)}")
    return script


sheet, output = runpy.run_path(project_script())["load_project"]("blend")

# the scene as it is posed for the first cell of the sheet (models have none)
if sheet is not None:
    sheet.rows[0][0]()
bpy.ops.wm.save_as_mainfile(filepath=output + ".blend")
