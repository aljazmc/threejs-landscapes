#!/bin/bash
#
# Helpers for the tests of the package's project.sh: a sandbox with a copy of
# project.sh, a few fake projects in assets-scripts/ and stand-ins for
# blender, python3, fluidsynth and ffmpeg (fake/), so a test can run
# project.sh without rendering anything or touching src/res.
#
# The stand-ins write each call to calls.log, "<tool> <arguments>", and exit 1
# when their arguments contain $FAIL_ON. python3 answers project.sh's
# "import <module>" without a log line, failing for the modules in $MISSING.
#
# Source it from a test in a folder beside it: . "$(dirname "$0")/../lib.sh"

PACKAGE=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
failures=0

# Make a sandbox and cd into it: assets-scripts/ with two Blender projects
# (shooter-sheet a PNG, shooter-model a GLB), two FluidSynth ones
# (shooter-zap an effect, shooter-tune music) and a folder of another theme
# in each, which project.sh leaves alone; bin/ holds the stand-ins and only
# the programs project.sh needs besides them. A new sandbox replaces the last.
sandbox() {

    [ -n "$SANDBOX" ] && rm -rf "$SANDBOX"
    SANDBOX=$(mktemp -d)
    trap 'rm -rf "$SANDBOX"' EXIT
    cp "$PACKAGE/project.sh" "$SANDBOX/"
    cd "$SANDBOX" || exit 1

    local blender=assets-scripts/blender/scripts fluidsynth=assets-scripts/fluidsynth/scripts
    mkdir -p "$blender/shooter-sheet" "$blender/shooter-model" "$blender/other-thing" \
        "$fluidsynth/shooter-zap" "$fluidsynth/shooter-tune" "$fluidsynth/other-noise" \
        assets-scripts/pillow/scripts src/res
    echo 'def sheet(): return Sheet(8, 8, [[None]])' > "$blender/shooter-sheet/sheet.py"
    printf 'EXPORT = "glb"\n\ndef model(): pass\n' > "$blender/shooter-model/model.py"
    echo 'def thing(): pass' > "$blender/other-thing/thing.py"
    echo 'def zap(): return normalize(noise(0.1))' > "$fluidsynth/shooter-zap/zap.py"
    echo 'def tune(): return Song(120, 8)' > "$fluidsynth/shooter-tune/tune.py"
    echo 'def noise(): pass' > "$fluidsynth/other-noise/noise.py"
    touch font.fnt font.png

    mkdir bin
    cp "$PACKAGE"/tests/sh/fake/* bin/
    chmod +x bin/*
    local tool
    for tool in dirname readlink find sort grep; do
        ln -s "$(command -v "$tool")" "bin/$tool"
    done
    : > calls.log

}

# project <arguments...>: runs ./project.sh with only bin/ on the PATH, its
# output in output.log; returns its exit code
project() {
    PATH="$SANDBOX/bin" ./project.sh "$@" > output.log 2>&1
}

# without <tool>: takes a stand-in off the PATH
without() {
    rm -f "$SANDBOX/bin/$1"
}

pass() {
    echo "ok: $1"
}

fail() {
    echo "FAIL: $1" >&2
    failures=$((failures + 1))
}

# check <description> <command...>: passes if the command succeeds
check() {
    local description=$1
    shift
    if "$@"; then
        pass "$description"
    else
        fail "$description"
    fi
}

# expect_calls <description> <expected calls.log>: what the stand-ins ran
expect_calls() {
    if [ "$(cat calls.log)" = "$2" ]; then
        pass "$1"
    else
        fail "$1: the tools ran"$'\n'"$(cat calls.log)"$'\n'"expected"$'\n'"$2"$'\n'"$(cat output.log)"
    fi
}

# expect_output <description> <text>: project.sh printed the text
expect_output() {
    if grep -qF -- "$2" output.log; then
        pass "$1"
    else
        fail "$1: no \"$2\" in"$'\n'"$(cat output.log)"
    fi
}

finish() {
    if [ "$failures" -gt 0 ]; then
        echo "FAILED: $failures" >&2
        exit 1
    fi
    echo "PASS"
}
