#!/bin/bash
#
# ./project.sh graphics stops before it runs anything without python3.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/graphics/test_needs_python3.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

without python3
project graphics
check "it fails without python3" test $? -eq 1
expect_output "it names python3" "python3 is required"
expect_calls "it runs nothing without python3" ""

finish
