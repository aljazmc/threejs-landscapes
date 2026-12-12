"""Runs the Python tests of the packages with unittest from the standard
library, so it needs no pytest. A package has up to two kinds of suites:

    <package>         packages/<package>/tests/py/unit/test_*.py
    <package>/<tool>  packages/<package>/assets-scripts/<tool>/tests/py,
                      the tests of the tool's scripts, one test a file in
                      tests/py/tests/ and its subfolders

    python3 pytests.py [package | package/tool ...]
    blender -b --factory-startup --python-exit-code 1 -P pytests.py -- [...]

A package names all its suites. With one suite it runs here; with more, or
none named (all of them), each runs in a process of its own (python3, or
Blender again), as the suites' helpers share module names (projects, ...).
Tests that need Blender, numpy or Pillow skip themselves where those are
missing, so it runs with any of Blender's, Inkscape's or FluidSynth's
Python; ./project.sh pytests runs it in the aljazmc/* images.
"""

import os
import subprocess
import sys
import unittest

try:
    import bpy
except ImportError:
    bpy = None

ROOT = os.path.dirname(os.path.abspath(__file__))
PACKAGES = os.path.join(ROOT, "packages")


def directory(suite):
    """The folder of a suite's tests, whether or not it exists."""
    package, _, tool = suite.partition("/")
    if tool:
        return os.path.join(PACKAGES, package, "assets-scripts", tool, "tests", "py")
    return os.path.join(PACKAGES, package, "tests", "py", "unit")


def suites_of(package):
    """The suites a package has: its unit tests, then one per tool."""
    found = [package] if os.path.isdir(directory(package)) else []
    tools = os.path.join(PACKAGES, package, "assets-scripts")
    if os.path.isdir(tools):
        found += [f"{package}/{tool}" for tool in sorted(os.listdir(tools))
                  if os.path.isdir(directory(f"{package}/{tool}"))]
    return found


def arguments():
    # Blender passes its own arguments before "--"
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1:]
    return [] if bpy else sys.argv[1:]


def expand(names):
    """The suites the arguments name; a package without suites stays as it
    is, so that it fails when it runs."""
    suites = []
    for name in names:
        suites += [name] if "/" in name else suites_of(name) or [name]
    return suites


def run_each(suites):
    if bpy:
        command = [bpy.app.binary_path, "-b", "--factory-startup",
                   "--python-exit-code", "1", "-P", __file__, "--"]
    else:
        command = [sys.executable, __file__]
    failed = [s for s in suites
              if subprocess.run(command + [s]).returncode != 0]
    where = f"Blender {bpy.app.version_string}" if bpy else \
        f"Python {sys.version.split()[0]}"
    print(f"\n{len(suites) - len(failed)} of {len(suites)} suites "
          f"passed with {where}" + (f"; failed: {', '.join(failed)}"
                                    if failed else ""))
    return not failed


def run(suite):
    start = directory(suite)
    if not os.path.isdir(start):
        print(f"{suite} has no Python tests", flush=True)
        return False
    print(f"\n=== {suite}", flush=True)
    tests = unittest.defaultTestLoader.discover(
        start, pattern="test_*.py", top_level_dir=start)
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    return result.wasSuccessful()


def main():
    names = arguments() or sorted(
        p for p in os.listdir(PACKAGES) if suites_of(p))
    suites = expand(names)
    ok = run(suites[0]) if len(suites) == 1 else run_each(suites)
    sys.exit(0 if ok else 1)


main()
