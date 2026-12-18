#!/bin/bash
#
# Helpers for the tests of ./project.sh clean: a throwaway git repository
# like this one, with the root's project.sh and .gitignore, a committed .js,
# generated files and folders (GONE) and files that must stay (KEEP), a
# folder outside it, and a stand-in for docker that logs its calls to
# $WORK/docker.log, noting whether docker-compose.yml was still there.
#
# Source it from a test: . "$(dirname "$0")/../../helpers/clean.sh"

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
WORK=$(mktemp -d)
export WORK
trap 'rm -rf "$WORK"' EXIT
failures=0

# shellcheck disable=SC2034 # KEEP and GONE are for the tests that source this
KEEP=(scripts/committed.js packages/game/src/index.ts .env .secrets CLAUDE.md .claude/settings.json .vimrc
    project.sh package.json)
# shellcheck disable=SC2034
GONE=(node_modules .yarn/berry .yarn/install-state.gz .cache packages/game/dist packages/game/tsconfig.tsbuildinfo
    packages/game/src/types.d.ts docker-compose.yml .pnp.cjs yarn.lock .ruff_cache scripts/__pycache__
    packages/game/assets-scripts/blender/__pycache__)

fail() {
    echo "FAIL: $1" >&2
    failures=$((failures + 1))
}

# Make the repository in $WORK/repo and cd into it; $WORK/outside holds
# keep.js and keep.d.ts, and $WORK/bin the stand-in for docker.
repository() {

    mkdir -p "$WORK/repo" "$WORK/outside" "$WORK/bin"
    cd "$WORK/repo" || exit 1
    git init -q
    cp "$ROOT/project.sh" "$ROOT/.gitignore" .
    echo '{}' > package.json
    mkdir -p node_modules/three .yarn/berry .cache packages/game/dist packages/game/src .claude scripts \
        .ruff_cache scripts/__pycache__ packages/game/assets-scripts/blender/__pycache__
    touch node_modules/three/index.js .yarn/berry/x .yarn/install-state.gz .cache/x \
        packages/game/dist/index.js packages/game/tsconfig.tsbuildinfo packages/game/src/types.d.ts \
        docker-compose.yml .pnp.cjs .env .secrets CLAUDE.md .claude/settings.json .vimrc \
        scripts/committed.js packages/game/src/index.ts yarn.lock .ruff_cache/x scripts/__pycache__/x.pyc \
        packages/game/assets-scripts/blender/__pycache__/x.pyc
    # Ruff has git ignore its cache with a .gitignore of its own
    echo '*' > .ruff_cache/.gitignore
    git add -f scripts/committed.js packages/game/src/index.ts project.sh .gitignore package.json
    touch "$WORK/outside/keep.js" "$WORK/outside/keep.d.ts"

    cat > "$WORK/bin/docker" << 'FAKE'
#!/bin/bash
echo "docker $* $([ -f docker-compose.yml ] && echo with-compose-file)" >> "$WORK/docker.log"
FAKE
    chmod +x "$WORK/bin/docker"
    : > "$WORK/docker.log"

}

# clean: ./project.sh clean of the repository with the stand-in for docker,
# from the directory it is called in; $CLEAN for its arguments
clean() {
    PATH="$WORK/bin:$PATH" "$WORK/repo/project.sh" clean ${CLEAN:+"$CLEAN"}
}

finish() {
    if [ "$failures" -gt 0 ]; then
        echo "FAILED: $failures" >&2
        exit 1
    fi
    echo PASS
}
