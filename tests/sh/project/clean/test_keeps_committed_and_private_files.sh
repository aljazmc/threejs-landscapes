#!/bin/bash
#
# ./project.sh clean keeps every file git tracks, even one named like a
# build, and the ignored files that are no build: .env, .secrets, the
# editor's and Claude's.
# Run from anywhere: bash tests/sh/project/clean/test_keeps_committed_and_private_files.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

clean > /dev/null || fail "clean failed"
for file in "${KEEP[@]}"; do
    [ -e "$file" ] || fail "it removed $file"
done
finish
