#!/bin/bash
#
# A fix that changes a test of a package, in packages/<package>/tests/,
# counts as tested; one that changes only a file named like a test elsewhere
# doesn't.

# shellcheck source=tests/sh/helpers/history.sh
source "$(dirname "$0")/../../helpers/history.sh"
history

commit 2026-12-05 "fix(hullbreach): keep the labels" packages/hullbreach/src/x.ts packages/hullbreach/tests/ts/e2e/labels.e2e.ts
commit 2026-12-06 "fix: spin the icons" packages/hullbreach/src/icons.ts packages/hullbreach/src/icons.test.ts

output=$(SINCE=2026-12-04 "$WORK/.github/test_per_fix.sh" 2>&1) && fail "it passed: $output"
[[ "$output" == *"fix: spin the icons: no test changed"* ]] || fail "the untested fix is not named: $output"
[[ "$output" != *"keep the labels"* ]] || fail "the test of a package did not count: $output"
[[ "$output" == *"FAILED: 1 of 2 fixes since 2026-12-04 without a test" ]] || fail "it said: $output"
echo PASS
