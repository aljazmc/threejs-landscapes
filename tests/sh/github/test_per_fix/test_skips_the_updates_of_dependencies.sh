#!/bin/bash
#
# Dependabot's updates of the dependencies, fix(deps):, change no code of the
# packages and need no test; any other fix still does.

# shellcheck source=tests/sh/helpers/history.sh
source "$(dirname "$0")/../../helpers/history.sh"
history

commit 2026-12-05 "fix(deps): bump three from 0.187.0 to 0.188.0" package.json
commit 2026-12-06 "fix(deps-dev): bump esbuild" package.json

output=$(SINCE=2026-12-04 "$WORK/.github/test_per_fix.sh" 2>&1) && fail "it passed: $output"
[[ "$output" != *"bump three"* ]] || fail "an update of a dependency was checked: $output"
[[ "$output" == *"FAILED: 1 of 1 fixes since 2026-12-04 without a test" ]] || fail "it said: $output"
echo PASS
