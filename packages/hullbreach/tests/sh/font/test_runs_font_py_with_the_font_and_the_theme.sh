#!/bin/bash
#
# ./project.sh font <font.fnt> runs font.py with the font and the theme.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/font/test_runs_font_py_with_the_font_and_the_theme.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

project font font.fnt
check "it succeeds" test $? -eq 0
expect_calls "font.py gets the font and the theme" \
    "python3 assets-scripts/pillow/scripts/font.py font.fnt shooter"
expect_output "it names what it writes" "Writing src/res/shooter-font.fnt"

finish
