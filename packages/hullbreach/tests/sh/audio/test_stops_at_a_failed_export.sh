#!/bin/bash
#
# ./project.sh audio fails at the first export that fails, without
# converting it to MP3 or writing the next.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/audio/test_stops_at_a_failed_export.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

ALL="python3 assets-scripts/fluidsynth/scripts/export.py shooter-tune
ffmpeg -hide_banner -loglevel error -y -i src/res/shooter-tune.ogg -c:a libmp3lame -q:a 4 src/res/shooter-tune.mp3
python3 assets-scripts/fluidsynth/scripts/export.py shooter-zap wav"

FAIL_ON=shooter-tune project audio
check "a failed export fails it" test $? -eq 1
expect_calls "it stops at the failed export, without ffmpeg" "$(echo "$ALL" | head -1)"

finish
