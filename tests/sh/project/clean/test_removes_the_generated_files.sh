#!/bin/bash
#
# ./project.sh clean removes node_modules, Yarn's files, the builds, the
# caches and docker-compose.yml.
# Run from anywhere: bash tests/sh/project/clean/test_removes_the_generated_files.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

clean > /dev/null || fail "clean failed"
for file in "${GONE[@]}"; do
    [ -e "$file" ] && fail "it left $file"
done
finish
