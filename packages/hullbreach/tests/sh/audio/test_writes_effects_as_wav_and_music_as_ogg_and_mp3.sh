#!/bin/bash
#
# ./project.sh audio writes every project of the theme, sorted, with
# export.py: an effect as WAV, music (a script with "Song(") as OGG, which
# ffmpeg turns into the MP3 for Safari. Other themes' folders are left
# alone.
#
# Runs in a sandbox (see ../lib.sh), so nothing is built.
# Run from anywhere: bash packages/hullbreach/tests/sh/audio/test_writes_effects_as_wav_and_music_as_ogg_and_mp3.sh

# shellcheck source=packages/hullbreach/tests/sh/lib.sh
. "$(dirname "$0")/../lib.sh"
sandbox

ALL="python3 assets-scripts/fluidsynth/scripts/export.py shooter-tune
ffmpeg -hide_banner -loglevel error -y -i src/res/shooter-tune.ogg -c:a libmp3lame -q:a 4 src/res/shooter-tune.mp3
python3 assets-scripts/fluidsynth/scripts/export.py shooter-zap wav"

project audio
check "it succeeds" test $? -eq 0
expect_calls "music as OGG and MP3, effects as WAV" "$ALL"
expect_output "it names the music it writes" "Writing src/res/shooter-tune.ogg and .mp3"
expect_output "it names the effects it writes" "Writing src/res/shooter-zap.wav"

finish
