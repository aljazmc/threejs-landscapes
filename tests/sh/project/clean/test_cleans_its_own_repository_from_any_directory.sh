#!/bin/bash
#
# ./project.sh clean, run from another directory, cleans its own repository
# and leaves the files of the directory it runs from alone.
# Run from anywhere: bash tests/sh/project/clean/test_cleans_its_own_repository_from_any_directory.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

(cd "$WORK/outside" && clean > /dev/null) || fail "clean failed"
[ -e "$WORK/repo/node_modules" ] && fail "it did not clean its repository"
for file in keep.js keep.d.ts; do
    [ -e "$WORK/outside/$file" ] || fail "it removed $file of the directory it ran from"
done
finish
