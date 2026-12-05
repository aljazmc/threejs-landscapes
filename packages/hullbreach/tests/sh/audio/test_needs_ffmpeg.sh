#!/bin/bash
#
# ./project.sh audio stops before it runs anything without ffmpeg.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/audio/test_needs_ffmpeg.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

without ffmpeg
project audio
check "it fails without ffmpeg" test $? -eq 1
expect_output "it names ffmpeg" "ffmpeg is required"
expect_calls "it runs nothing without ffmpeg" ""

finish
