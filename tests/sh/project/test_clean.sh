#!/bin/bash
#
# ./project.sh clean removes the generated files of its own repository,
# whichever directory it runs from, and nothing else: no committed file
# (even one named like a build), no .env or .secrets, no editor or Claude
# files, nothing outside the repository. -n only lists, a copy outside a
# repository removes nothing, and it stops the container through
# docker compose before docker-compose.yml goes.
#
# Runs in a throwaway git repository with a stand-in for docker.
# Run from anywhere: bash tests/sh/project/test_clean.sh

ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
failures=0

fail() {
    echo "FAIL: $1" >&2
    failures=$((failures + 1))
}

# a repository like this one: its .gitignore, a committed .js, generated
# files and folders, and files that must stay
repository() {

    rm -rf "${WORK:?}/repo" "${WORK:?}/outside" "${WORK:?}/bin"
    mkdir -p "$WORK/repo" "$WORK/outside" "$WORK/bin"
    cd "$WORK/repo" || exit 1
    git init -q
    cp "$ROOT/project.sh" "$ROOT/.gitignore" .
    echo '{}' > package.json
    mkdir -p node_modules/three .yarn/berry .cache packages/game/dist packages/game/src .claude scripts
    touch node_modules/three/index.js .yarn/berry/x .yarn/install-state.gz .cache/x \
        packages/game/dist/index.js packages/game/tsconfig.tsbuildinfo packages/game/src/types.d.ts \
        docker-compose.yml .pnp.cjs .env .secrets CLAUDE.md .claude/settings.json .vimrc \
        scripts/committed.js packages/game/src/index.ts
    git add -f scripts/committed.js packages/game/src/index.ts project.sh .gitignore package.json
    touch "$WORK/outside/keep.js" "$WORK/outside/keep.d.ts"

    # the stand-in for docker logs its call, and that docker-compose.yml was still there
    cat > "$WORK/bin/docker" << 'FAKE'
#!/bin/bash
echo "docker $* $([ -f docker-compose.yml ] && echo with-compose-file)" >> "$WORK/docker.log"
FAKE
    chmod +x "$WORK/bin/docker"
    : > "$WORK/docker.log"

}

KEEP=(scripts/committed.js packages/game/src/index.ts .env .secrets CLAUDE.md .claude/settings.json .vimrc project.sh package.json)
GONE=(node_modules .yarn/berry .yarn/install-state.gz .cache packages/game/dist packages/game/tsconfig.tsbuildinfo
    packages/game/src/types.d.ts docker-compose.yml .pnp.cjs)

repository
export WORK
(cd "$WORK/outside" && PATH="$WORK/bin:$PATH" "$WORK/repo/project.sh" clean > /dev/null) || fail "clean failed"
for file in "${KEEP[@]}"; do
    [ -e "$WORK/repo/$file" ] || fail "it removed $file"
done
for file in "${GONE[@]}"; do
    [ -e "$WORK/repo/$file" ] && fail "it left $file"
done
for file in keep.js keep.d.ts; do
    [ -e "$WORK/outside/$file" ] || fail "it removed $file of the directory it ran from"
done
grep -q "^docker compose down -v --remove-orphans with-compose-file$" "$WORK/docker.log" ||
    fail "it did not stop the container while docker-compose.yml was there: $(cat "$WORK/docker.log")"
grep -q -- "--rmi" "$WORK/docker.log" && fail "it removed the shared image"

repository
output=$(PATH="$WORK/bin:$PATH" ./project.sh clean -n) || fail "clean -n failed"
for file in "${GONE[@]}"; do
    [ -e "$file" ] || fail "clean -n removed $file"
    [[ "$output" == *"would remove $file"* ]] || fail "clean -n does not list $file: $output"
done
[[ "$output" != *committed.js* && "$output" != *.env* && "$output" != *CLAUDE.md* ]] ||
    fail "clean -n lists a file that must stay: $output"
[ -s "$WORK/docker.log" ] && fail "clean -n ran docker"

repository
rm -rf .git
output=$(PATH="$WORK/bin:$PATH" ./project.sh clean 2>&1) && fail "it cleaned outside a git repository"
[[ "$output" == *"is not the root of a git repository"* ]] || fail "it said: $output"
[ -e node_modules ] || fail "it removed node_modules outside a git repository"

repository
output=$(./project.sh clean nosuch 2>&1) && fail "clean nosuch passed"
[[ "$output" == *"usage: ./project.sh clean [-n]"* ]] || fail "clean nosuch said: $output"
[ -e node_modules ] || fail "clean nosuch removed node_modules"

if [ "$failures" -gt 0 ]; then
    echo "FAILED: $failures" >&2
    exit 1
fi
echo PASS
