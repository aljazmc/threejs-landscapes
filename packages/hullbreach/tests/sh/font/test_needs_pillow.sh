#!/bin/bash
#
# ./project.sh font stops before it runs anything without Pillow.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/font/test_needs_pillow.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

MISSING=PIL project font font.fnt
check "it fails without Pillow" test $? -eq 1
expect_output "it names Pillow" "python3 with Pillow is required"
expect_calls "it runs nothing without Pillow" ""

finish
