"""Runs code inside Blender for the tests, which themselves run on plain
Python: Blender builds every project in its factory startup file, with
common.load_project() as the exporters do, measures the scene (each
mesh's faces, triangles, bounds in the world and materials, each empty's
place) and prints the measurements as JSON, which the tests check.

Nothing is written into the repository: load_project() gets a temporary
target folder, removed afterwards. Needs blender on the PATH.
"""
import json
import os
import shutil
import subprocess
import sys

import projects

BLENDER = shutil.which("blender")

PROBE = '''
import json, math, sys, tempfile
sys.path.insert(0, SCRIPTS_DIR)
import bpy
from common import load_project

TMP = tempfile.mkdtemp()
results = {}
for project in PROJECTS:
    sys.argv = ["blender", "--", project]
    try:
        built, _ = load_project(TMP)
    except Exception as error:
        results[project] = {"error": f"{type(error).__name__}: {error}"}
        continue
    bpy.context.view_layer.update()
    found = {"kind": "model" if built is None else type(built).__name__}
    if built is not None:
        found.update(width=built.width, height=built.height,
                     rows=[[cell is None or callable(cell) for cell in row] for row in built.rows],
                     cells=sum(cell is not None for row in built.rows for cell in row))
    meshes = []
    empties = {}
    for obj in bpy.context.scene.objects:
        if obj.type == "EMPTY":
            empties[obj.name] = list(obj.matrix_world.translation)
        if obj.type != "MESH":
            continue
        mesh = obj.data
        mesh.calc_loop_triangles()
        points = [obj.matrix_world @ v.co for v in mesh.vertices]
        coords = [c for p in points for c in p]
        meshes.append({"name": obj.name, "faces": len(mesh.polygons),
                       "triangles": len(mesh.loop_triangles),
                       "min": [min(p[i] for p in points) for i in range(3)] if points else None,
                       "max": [max(p[i] for p in points) for i in range(3)] if points else None,
                       "not_finite": sum(not math.isfinite(c) for c in coords),
                       "invalid": mesh.copy().validate(verbose=False),
                       "materials": sum(1 for m in mesh.materials if m is not None),
                       "material_names": [m.name for m in mesh.materials if m is not None]})
    found["meshes"] = meshes
    found["empties"] = empties
    results[project] = found
print("RESULT " + json.dumps(results))
'''


def probe(timeout=1800):
    """{project: measurements} of every project, built in one Blender."""
    script = (PROBE.replace("SCRIPTS_DIR", repr(str(projects.SCRIPTS)))
              .replace("PROJECTS", repr(projects.projects())))
    result = subprocess.run(
        [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python-expr", script],
        capture_output=True, text=True, timeout=timeout, cwd=projects.PACKAGE, check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    lines = [line for line in result.stdout.splitlines() if line.startswith("RESULT ")]
    if result.returncode != 0 or not lines:
        raise AssertionError(f"Blender failed (exit {result.returncode}):\n"
                             + (result.stdout + result.stderr)[-3000:])
    return json.loads(lines[-1][len("RESULT "):])


_probed = []


def probed():
    """probe(), once per test run: the tests share its measurements. A build
    that failed fails again, unbuilt."""
    if not _probed:
        try:
            _probed.append(probe())
        except AssertionError as error:
            _probed.append(error)
    if isinstance(_probed[0], AssertionError):
        raise _probed[0]
    return _probed[0]


def skip_reason():
    return None if BLENDER else "needs blender on the PATH"


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
