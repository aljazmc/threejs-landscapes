#!/bin/bash
#
# ./project.sh clean -n lists the generated files and nothing that must
# stay, removes nothing and runs no docker.
# Run from anywhere: bash tests/sh/project/clean/test_dry_run_only_lists.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

output=$(CLEAN=-n clean) || fail "clean -n failed"
for file in "${GONE[@]}"; do
    [ -e "$file" ] || fail "clean -n removed $file"
    [[ "$output" == *"would remove $file"* ]] || fail "clean -n does not list $file: $output"
done
for file in "${KEEP[@]}"; do
    [[ "$output" != *"would remove $file"* ]] || fail "clean -n lists $file, which must stay"
done
[ -s "$WORK/docker.log" ] && fail "clean -n ran docker"
finish
