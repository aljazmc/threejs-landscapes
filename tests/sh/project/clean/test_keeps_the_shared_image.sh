#!/bin/bash
#
# ./project.sh clean leaves the node image, which other projects share.
# Run from anywhere: bash tests/sh/project/clean/test_keeps_the_shared_image.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

clean > /dev/null || fail "clean failed"
grep -q -- "--rmi" "$WORK/docker.log" && fail "it removed the image: $(cat "$WORK/docker.log")"
finish
