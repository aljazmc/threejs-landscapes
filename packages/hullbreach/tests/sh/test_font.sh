#!/bin/bash
#
# ./project.sh font <font.fnt> runs font.py with the font and the theme; it
# needs the .png beside the .fnt and python3 with Pillow.
#
# Runs in a sandbox (see lib.sh), so nothing is drawn.
# Run from anywhere: bash packages/hullbreach/tests/sh/test_font.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/lib.sh"
sandbox

project font font.fnt
check "it succeeds" test $? -eq 0
expect_calls "font.py gets the font and the theme" \
    "python3 assets-scripts/pillow/scripts/font.py font.fnt shooter"
expect_output "it names what it writes" "Writing src/res/shooter-font.fnt"

: > calls.log
FAIL_ON=font.py project font font.fnt
check "a failed font.py fails it" test $? -eq 1

: > calls.log
rm font.png
project font font.fnt
check "it fails without the .png" test $? -eq 1
expect_output "it prints its usage without the .png" "usage: ./project.sh font <font.fnt"
expect_calls "it runs nothing without the .png" ""

sandbox
MISSING=PIL project font font.fnt
check "it fails without Pillow" test $? -eq 1
expect_output "it names Pillow" "python3 with Pillow is required"
expect_calls "it runs nothing without Pillow" ""

finish
