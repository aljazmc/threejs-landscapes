#!/bin/bash
#
# ./project.sh audio stops before it runs anything without fluidsynth.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/audio/test_needs_fluidsynth.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

without fluidsynth
project audio
check "it fails without fluidsynth" test $? -eq 1
expect_output "it names fluidsynth" "fluidsynth is required"
expect_calls "it runs nothing without fluidsynth" ""

finish
