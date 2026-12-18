#!/bin/bash
#
# ./project.sh clean prints nothing when it succeeds, so that it is quiet in
# ~/Projects/usbsyncto.sh, which runs the clean of every project.
# Run from anywhere: bash tests/sh/project/clean/test_prints_nothing.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

output=$(clean 2>&1) || fail "clean failed"
[ -z "$output" ] || fail "clean printed: $output"
finish
