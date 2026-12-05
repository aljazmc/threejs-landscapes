#!/bin/bash
#
# ./project.sh audio writes every project of the theme, sorted, with
# export.py: an effect as WAV, music (a script with "Song(") as OGG, which
# ffmpeg turns into the MP3 for Safari; it leaves the folders of other
# themes alone, stops at the first export that fails, and needs python3
# with numpy, fluidsynth and ffmpeg.
#
# Runs in a sandbox (see lib.sh), so nothing plays.
# Run from anywhere: bash packages/hullbreach/tests/sh/test_audio.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/lib.sh"
sandbox

ALL="python3 assets-scripts/fluidsynth/scripts/export.py shooter-tune
ffmpeg -hide_banner -loglevel error -y -i src/res/shooter-tune.ogg -c:a libmp3lame -q:a 4 src/res/shooter-tune.mp3
python3 assets-scripts/fluidsynth/scripts/export.py shooter-zap wav"

project audio
check "it succeeds" test $? -eq 0
expect_calls "music as OGG and MP3, effects as WAV" "$ALL"
expect_output "it names the music it writes" "Writing src/res/shooter-tune.ogg and .mp3"
expect_output "it names the effects it writes" "Writing src/res/shooter-zap.wav"

: > calls.log
FAIL_ON=shooter-tune project audio
check "a failed export fails it" test $? -eq 1
expect_calls "it stops at the failed export, without ffmpeg" "$(echo "$ALL" | head -1)"

: > calls.log
FAIL_ON=libmp3lame project audio
check "a failed MP3 fails it" test $? -eq 1
expect_calls "it stops at the failed MP3" "$(echo "$ALL" | head -2)"

sandbox
MISSING=numpy project audio
check "it fails without numpy" test $? -eq 1
expect_output "it names numpy" "python3 with numpy is required"
expect_calls "it runs nothing without numpy" ""

for tool in python3 fluidsynth ffmpeg; do
    sandbox
    without "$tool"
    project audio
    check "it fails without $tool" test $? -eq 1
    expect_output "it names $tool" "$tool is required"
    expect_calls "it runs nothing without $tool" ""
done

finish
