#!/bin/bash
#
# ./project.sh audio fails when ffmpeg cannot write the MP3 of the music.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/audio/test_stops_at_a_failed_mp3.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

ALL="python3 assets-scripts/fluidsynth/scripts/export.py shooter-tune
ffmpeg -hide_banner -loglevel error -y -i src/res/shooter-tune.ogg -c:a libmp3lame -q:a 4 src/res/shooter-tune.mp3
python3 assets-scripts/fluidsynth/scripts/export.py shooter-zap wav"

FAIL_ON=libmp3lame project audio
check "a failed MP3 fails it" test $? -eq 1
expect_calls "it stops at the failed MP3" "$(echo "$ALL" | head -2)"

finish
