#!/bin/bash
#
# ./project.sh without a command, or with one it lacks, prints its usage,
# fails and runs no tool.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/usage/test_prints_the_usage_for_an_unknown_command.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

for arguments in "" nosuch "graphics2" "ls -la"; do
    # shellcheck disable=SC2086 # the words are the arguments
    project $arguments
    check "'$arguments' fails" test $? -eq 1
    expect_output "'$arguments' prints the usage" "usage: ./project.sh graphics | audio | font <font.fnt>"
done
expect_calls "no tool ran" ""

finish
