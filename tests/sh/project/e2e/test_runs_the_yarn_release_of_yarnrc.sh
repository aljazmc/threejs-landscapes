#!/bin/bash
#
# ./project.sh e2e runs Playwright with the Yarn release that .yarnrc.yml
# names in yarnPath, one that the repository has, not a release it had before.
# Run from anywhere: bash tests/sh/project/e2e/test_runs_the_yarn_release_of_yarnrc.sh

ROOT=$(cd "$(dirname "$0")/../../../.." && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
failures=0

fail() {
    echo "FAIL: $1" >&2
    failures=$((failures + 1))
}

# the project with Playwright installed, and a stand-in for docker that logs
# its arguments
mkdir -p "$WORK/repo/node_modules/playwright" "$WORK/bin"
cp "$ROOT/project.sh" "$ROOT/.yarnrc.yml" "$WORK/repo/"
echo '{}' > "$WORK/repo/node_modules/playwright/package.json"
cat > "$WORK/bin/docker" << 'FAKE'
#!/bin/bash
echo "$*" > "$WORK/docker.log"
FAKE
chmod +x "$WORK/bin/docker"
export WORK

(cd "$WORK/repo" && PATH="$WORK/bin:$PATH" ./project.sh e2e --project=hullbreach > /dev/null) || fail "e2e failed"

yarn=$(sed -n 's/^yarnPath: *//p' "$ROOT/.yarnrc.yml")
[ -f "$ROOT/$yarn" ] || fail "yarnPath of .yarnrc.yml, $yarn, is not in the repository"
grep -qF " node $yarn e2e --project=hullbreach" "$WORK/docker.log" \
    || fail "it did not run $yarn e2e with the arguments: $(cat "$WORK/docker.log" 2> /dev/null)"

if [ "$failures" -gt 0 ]; then
    echo "FAILED: $failures" >&2
    exit 1
fi
echo PASS
