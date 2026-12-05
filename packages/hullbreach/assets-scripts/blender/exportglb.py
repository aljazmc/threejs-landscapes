import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common import load_project  # isort: split

# after common, which puts the package's blender-scripts first on the path
import shooter

# Projects declaring EXPORT = "glb" build a model instead of a sheet. The
# package's shooter.py exports it as binary glTF with export_glb(output),
# which bakes the colors into a palette image.
_, output = load_project("src/res")

shooter.export_glb(output)
