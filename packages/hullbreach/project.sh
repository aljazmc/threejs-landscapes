#!/bin/bash

## Regenerates the files of src/res on the host with the export scripts in
## assets-scripts/: ./project.sh graphics | audio | font <font.fnt>

cd "$(dirname "$(readlink -f "$0")")" || exit 1

# the prefix of the projects and of the files they make
THEME=shooter
# the module of assets-scripts/blender with the level's layout()
MAP=shipmap
SCRIPTS=assets-scripts

# no __pycache__ in the scripts' directories
export PYTHONDONTWRITEBYTECODE=1

require() {

    for bin in "$@"; do
        if ! command -v "$bin" > /dev/null 2>&1; then
            echo "$bin is required. Exiting..."
            exit 1
        fi
    done

}

require_module() {

    if ! python3 -c "import $1" > /dev/null 2>&1; then
        echo "python3 with $2 is required. Exiting..."
        exit 1
    fi

}

# the projects in a scripts directory: its <theme>-<name> subdirectories
projects() {

    find "$1" -mindepth 1 -maxdepth 1 -type d -name "$THEME-*" -printf '%f\n' | sort

}

graphics() {

    ## Writes src/res/<theme>-map.txt from assets-scripts/blender/scripts/<MAP>.py and
    ## renders assets-scripts/blender/scripts/<theme>-<name>/<name>.py with Blender into
    ## src/res/<theme>-<name>.png or, for projects declaring EXPORT = "glb",
    ## into the model src/res/<theme>-<name>.glb
    require blender python3

    echo "Writing src/res/$THEME-map.txt"
    python3 "$SCRIPTS/blender/scripts/exportmap.py" "$MAP" "$THEME" || exit 1

    for project in $(projects "$SCRIPTS/blender/scripts"); do
        format=png
        grep -qs '^EXPORT = "glb"' "$SCRIPTS/blender/scripts/$project/${project##*-}.py" && format=glb
        echo "Rendering src/res/$project.$format"
        blender -b --python-exit-code 1 -P "$SCRIPTS/blender/scripts/export$format.py" -- "$project" > /dev/null || exit 1
    done

}

audio() {

    ## Writes assets-scripts/fluidsynth/scripts/<theme>-<name>/<name>.py into src/res:
    ## sound effects synthesized with numpy as <theme>-<name>.wav, or, for
    ## projects returning a Song, music played by FluidSynth with a GM
    ## soundfont as <theme>-<name>.ogg and .mp3 (for Safari, which decodes no
    ## Ogg Vorbis)
    require python3 fluidsynth ffmpeg
    require_module numpy numpy

    for project in $(projects "$SCRIPTS/fluidsynth/scripts"); do
        if grep -qs 'Song(' "$SCRIPTS/fluidsynth/scripts/$project/${project##*-}.py"; then
            echo "Writing src/res/$project.ogg and .mp3"
            python3 "$SCRIPTS/fluidsynth/scripts/export.py" "$project" || exit 1
            ffmpeg -hide_banner -loglevel error -y -i "src/res/$project.ogg" \
                -c:a libmp3lame -q:a 4 "src/res/$project.mp3" || exit 1
        else
            echo "Writing src/res/$project.wav"
            python3 "$SCRIPTS/fluidsynth/scripts/export.py" "$project" wav || exit 1
        fi
    done

}

font() {

    ## Writes src/res/<theme>-font.fnt and .png with assets-scripts/pillow/scripts/font.py:
    ## the Pixel Operator pixel font with the Polish and Slovenian letters it
    ## lacks
    if [[ ! -f "$1" || ! -f "${1%.fnt}.png" ]]; then
        echo "usage: ./project.sh font <font.fnt, with its .png beside it>"
        exit 1
    fi
    require python3
    require_module PIL Pillow

    echo "Writing src/res/$THEME-font.fnt"
    python3 "$SCRIPTS/pillow/scripts/font.py" "$1" "$THEME" || exit 1

}

usage() {

    echo "usage: ./project.sh graphics | audio | font <font.fnt>"
    exit 1

}

case "$1" in
    graphics) graphics ;;
    audio) audio ;;
    font) font "$2" ;;
    *) usage ;;
esac
