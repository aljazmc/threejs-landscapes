#!/bin/bash
#
# ./project.sh audio stops before it runs anything without numpy.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/audio/test_needs_numpy.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

MISSING=numpy project audio
check "it fails without numpy" test $? -eq 1
expect_output "it names numpy" "python3 with numpy is required"
expect_calls "it runs nothing without numpy" ""

finish
