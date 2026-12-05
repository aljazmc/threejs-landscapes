#!/bin/bash
#
# ./project.sh graphics writes the map with exportmap.py, then hands every
# project of the theme to Blender, sorted: exportglb.py when its script
# declares EXPORT = "glb", exportpng.py otherwise. Other themes' folders are
# left alone.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/graphics/test_exports_the_map_then_each_project.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

ALL="python3 assets-scripts/blender/scripts/exportmap.py shipmap shooter
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportglb.py -- shooter-model
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportpng.py -- shooter-sheet"

project graphics
check "it succeeds" test $? -eq 0
expect_calls "the map, then each project of the theme with its exporter" "$ALL"
expect_output "it names what it writes" "Rendering src/res/shooter-model.glb"

finish
