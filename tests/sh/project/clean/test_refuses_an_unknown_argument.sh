#!/bin/bash
#
# ./project.sh clean with an argument it lacks prints its usage and removes
# nothing.
# Run from anywhere: bash tests/sh/project/clean/test_refuses_an_unknown_argument.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

output=$(CLEAN=nosuch clean 2>&1) && fail "clean nosuch passed"
[[ "$output" == *"usage: ./project.sh clean [-n]"* ]] || fail "clean nosuch said: $output"
[ -e node_modules ] || fail "clean nosuch removed node_modules"
finish
