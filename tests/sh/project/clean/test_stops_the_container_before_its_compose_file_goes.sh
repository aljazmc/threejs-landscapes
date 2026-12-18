#!/bin/bash
#
# ./project.sh clean stops the container with docker compose while
# docker-compose.yml is still there, which it needs.
# Run from anywhere: bash tests/sh/project/clean/test_stops_the_container_before_its_compose_file_goes.sh

# shellcheck source=tests/sh/helpers/clean.sh
. "$(dirname "$0")/../../helpers/clean.sh"
repository

clean > /dev/null || fail "clean failed"
grep -q "^docker compose --progress quiet down -v --remove-orphans with-compose-file$" "$WORK/docker.log" ||
    fail "it did not stop the container while docker-compose.yml was there: $(cat "$WORK/docker.log")"
finish
