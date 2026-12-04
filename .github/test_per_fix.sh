#!/bin/bash
#
# Every fix comes with a test: each commit since SINCE whose subject is a
# conventional "fix" (fix: or fix(scope):) has to change a file in a tests/
# folder, the root's or a package's, the test that fails without the fix.
# Merges are skipped, and so are Dependabot's updates of the dependencies,
# fix(deps):, which change no code of the packages.
#
# .github/test_per_fix.sh [revision]   the history of HEAD by default

SINCE=${SINCE:-2026-12-04}

cd "$(dirname "$0")/.." || exit 1
revision=${1:-HEAD}
# a day alone starts at midnight: git reads a date without a time as that
# day at the time it runs
since=$SINCE
[[ "$since" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] && since="$since 00:00:00"

missing=0
checked=0
while IFS=$'\t' read -r commit subject; do
    [[ "$subject" =~ ^fix(\([^\)]*\))?!?: ]] || continue
    [[ "$subject" =~ ^fix\(deps\): ]] && continue
    checked=$((checked + 1))
    if ! git diff-tree --root --no-commit-id --name-only -r "$commit" | grep -qE '(^|/)tests/'; then
        echo "FAIL: ${commit:0:7} $subject: no test changed" >&2
        missing=$((missing + 1))
    fi
done < <(git log --no-merges --since="$since" --format='%H%x09%s' "$revision")

if [ "$missing" -gt 0 ]; then
    echo "FAILED: $missing of $checked fixes since $SINCE without a test" >&2
    exit 1
fi
echo "PASS: $checked fixes since $SINCE, each with a test"
