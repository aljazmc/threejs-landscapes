#!/bin/bash
#
# ./project.sh graphics writes the map with exportmap.py, then hands every
# project of the theme to Blender, sorted, with exportglb.py when its script
# declares EXPORT = "glb" and exportpng.py otherwise; it leaves the folders
# of other themes alone, runs from any directory, stops at the first export
# that fails, and needs blender and python3.
#
# Runs in a sandbox (see lib.sh), so nothing renders.
# Run from anywhere: bash packages/hullbreach/tests/sh/test_graphics.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/lib.sh"
sandbox

ALL="python3 assets-scripts/blender/scripts/exportmap.py shipmap shooter
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportglb.py -- shooter-model
blender -b --python-exit-code 1 -P assets-scripts/blender/scripts/exportpng.py -- shooter-sheet"

project graphics
check "it succeeds" test $? -eq 0
expect_calls "the map, then each project of the theme with its exporter" "$ALL"
expect_output "it names what it writes" "Rendering src/res/shooter-model.glb"

: > calls.log
(cd / && PATH="$SANDBOX/bin" "$SANDBOX/project.sh" graphics > /dev/null 2>&1)
expect_calls "it runs from any directory" "$ALL"

: > calls.log
FAIL_ON=shooter-model project graphics
check "a failed export fails it" test $? -eq 1
expect_calls "it stops at the failed export" "$(echo "$ALL" | head -2)"

: > calls.log
FAIL_ON=exportmap project graphics
check "a failed map fails it" test $? -eq 1
expect_calls "it renders nothing after a failed map" "$(echo "$ALL" | head -1)"

for tool in blender python3; do
    sandbox
    without "$tool"
    project graphics
    check "it fails without $tool" test $? -eq 1
    expect_output "it names $tool" "$tool is required"
    expect_calls "it runs nothing without $tool" ""
done

finish
