#!/bin/bash
#
# ./project.sh graphics fails at the first export that fails, and renders
# nothing after it.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/graphics/test_stops_at_a_failed_export.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

ALL="python3 assets-scripts/blender/scripts/exportmap.py shipmap shooter
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportglb.py -- shooter-model
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportpng.py -- shooter-sheet"

FAIL_ON=shooter-model project graphics
check "a failed export fails it" test $? -eq 1
expect_calls "it stops at the failed export" "$(echo "$ALL" | head -2)"

finish
