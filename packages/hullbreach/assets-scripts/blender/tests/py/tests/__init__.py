"""The Python tests of the Blender scripts, one test a file. unittest
discover finds them here, as a package, and puts tests/py first on
sys.path, so they import the helpers there: load_common, projects,
map_file, blender. The tests of tests/scenes build every project in
Blender and skip without blender on the PATH; the others need only Python.

Run all: python3 -m unittest discover tests/py
Run one: python3 -m unittest discover tests/py -p test_floors_are_walled_in.py
(from assets-scripts/blender; pytests.py at the root runs them all)
"""
