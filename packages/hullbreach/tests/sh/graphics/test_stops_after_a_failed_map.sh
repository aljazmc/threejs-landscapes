#!/bin/bash
#
# ./project.sh graphics renders nothing when writing the map fails.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/graphics/test_stops_after_a_failed_map.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

ALL="python3 assets-scripts/blender/scripts/exportmap.py shipmap shooter
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportglb.py -- shooter-model
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportpng.py -- shooter-sheet"

FAIL_ON=exportmap project graphics
check "a failed map fails it" test $? -eq 1
expect_calls "it renders nothing after a failed map" "$(echo "$ALL" | head -1)"

finish
