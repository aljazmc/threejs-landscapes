#!/bin/bash
#
# ./project.sh font fails when font.py does.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/font/test_fails_when_font_py_fails.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

FAIL_ON=font.py project font font.fnt
check "a failed font.py fails it" test $? -eq 1

finish
