#!/bin/bash
#
# ./project.sh clean in a copy outside a git repository says so and
# removes nothing.
# Run from anywhere: bash tests/sh/project/clean/test_refuses_outside_a_git_repository.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

rm -rf .git
output=$(clean 2>&1) && fail "it cleaned outside a git repository"
[[ "$output" == *"is not the root of a git repository"* ]] || fail "it said: $output"
[ -e node_modules ] || fail "it removed node_modules"
[ -s "$WORK/docker.log" ] && fail "it ran docker"
finish
