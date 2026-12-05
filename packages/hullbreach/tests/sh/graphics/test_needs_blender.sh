#!/bin/bash
#
# ./project.sh graphics stops before it runs anything without blender.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/graphics/test_needs_blender.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

without blender
project graphics
check "it fails without blender" test $? -eq 1
expect_output "it names blender" "blender is required"
expect_calls "it runs nothing without blender" ""

finish
