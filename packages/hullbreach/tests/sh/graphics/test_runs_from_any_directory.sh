#!/bin/bash
#
# ./project.sh graphics works in its package whichever directory it runs
# from.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/graphics/test_runs_from_any_directory.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

ALL="python3 assets-scripts/blender/scripts/exportmap.py shipmap shooter
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportglb.py -- shooter-model
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportpng.py -- shooter-sheet"

(cd / && PATH="$SANDBOX/bin" "$SANDBOX/project.sh" graphics > /dev/null 2>&1)
expect_calls "it runs from any directory" "$ALL"

finish
