#!/bin/bash
#
# ./project.sh font prints its usage and runs nothing when the .png atlas
# is not beside the .fnt.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/font/test_needs_the_png_beside_the_fnt.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

rm font.png
project font font.fnt
check "it fails without the .png" test $? -eq 1
expect_output "it prints its usage without the .png" "usage: ./project.sh font <font.fnt"
expect_calls "it runs nothing without the .png" ""

finish
