#!/bin/bash

## Variables

#PROJECT_NAME=`echo ${PWD##*/}` ## PROJECT_NAME = parent directory
PROJECT_UID=$(id -u)
PROJECT_GID=$(id -g)

## Functions

clean() {

    ## Removes what installs, builds and test runs leave behind: the node
    ## container, node_modules, Yarn's files, the builds, the caches and
    ## docker-compose.yml: ./project.sh clean [-n], -n listing them only;
    ## without -n it prints nothing unless something fails.
    ## It works in the repository of this script whichever directory it runs
    ## from, and removes only files git ignores and does not track, so never a
    ## committed file, .env, .secrets or the editor's and Claude's files. The
    ## image stays, as other projects share it.
    local dry=""
    case "${1:-}" in
        "") ;;
        -n | --dry-run) dry=1 ;;
        *)
            echo "usage: ./project.sh clean [-n]" >&2
            exit 1
            ;;
    esac

    local root
    root=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")
    cd "$root" || exit 1
    if [[ ! -f package.json || "$(git rev-parse --show-toplevel 2> /dev/null)" != "$root" ]]; then
        echo "clean: $root is not the root of a git repository with package.json, nothing removed" >&2
        exit 1
    fi

    # whole folders, each only if git ignores it and tracks nothing in it
    local folders=(coverage node_modules .cache .npm .ruff_cache .yarn/berry .yarn/bin .yarn/cache .yarn/sdks .yarn/unplugged)
    local folder
    for folder in packages/*/dist; do
        folders+=("$folder")
    done
    # Python's bytecode, wherever the tests and the asset scripts ran
    while IFS= read -r -d '' folder; do
        folders+=("${folder#./}")
    done < <(find . \( -name .git -o -name node_modules \) -prune -o -type d -name __pycache__ -print0)

    # generated files anywhere else, by name
    local files=() file
    while IFS= read -r -d '' file; do
        case "${file##*/}" in
            *.d.ts | *.js | *.jsx | *.pyc | *.tsbuildinfo | .env.yarn | .pnp.cjs | .pnp.loader.mjs | docker-compose.yml | install-state.gz | yarn.lock)
                files+=("$file")
                ;;
        esac
    done < <(git ls-files -z --others --ignored --exclude-standard -- . "${folders[@]/#/:!:}")

    local remove=()
    for folder in "${folders[@]}"; do
        [[ -e "$folder" ]] || continue
        if ! git check-ignore -q "$folder/"; then
            echo "clean: keeping $folder, git does not ignore it" >&2
        elif [[ -n "$(git ls-files -- "$folder")" ]]; then
            echo "clean: keeping $folder, git tracks files in it" >&2
        else
            remove+=("$folder")
        fi
    done
    remove+=("${files[@]}")

    if [[ -n "$dry" ]]; then
        [[ -f docker-compose.yml ]] && echo "would stop and remove the node container"
        for file in "${remove[@]}"; do
            echo "would remove $file"
        done
        return 0
    fi

    # before docker-compose.yml goes, which it needs
    if [[ -f docker-compose.yml ]] && command -v docker > /dev/null; then
        docker compose --progress quiet down -v --remove-orphans
    fi
    for file in "${remove[@]}"; do
        rm -rf -- "$file"
    done

}


compose() {

if [[ ! -f docker-compose.yml ]]; then
    cat << EOF > docker-compose.yml
services:
    node:
        image: aljazmc/node-debian:26.15.0-20261217@sha256:42fc5441fdd133877610fce09da2e35891cb6c2f7eaf0cc1d9c27083d4af9da7
        working_dir: $PWD
        volumes:
            - .:$PWD
        environment:
            HOME: $PWD
            NODE_AUTH_TOKEN: npm_000000000000000000000000000000000000
            NODE_ENV: development
            NODE_OPTIONS: "--experimental-vm-modules --no-webstorage"
            NODE_NO_WARNINGS: "1"
            PATH: "$PATH:$HOME/.yarn/releases/"
        network_mode: host
EOF
fi

}

composehack() {

    if  ! grep -q "user" "docker-compose.yml"; then
        echo "Adding user configuration line to docker-compose.yml for GNU/Linux users."
        sed -i "/working_dir\:/{s@^\( \+\)@\1user\: $PROJECT_UID\:$PROJECT_GID\n\1@}" docker-compose.yml
    fi

}

e2e() {

    ## Runs the Playwright tests (packages/*/tests/ts/e2e/*.e2e.ts) in
    ## aljazmc/chromium-debian, with its Chromium and Node:
    ## ./project.sh e2e [playwright test arguments...], e.g. --project=hullbreach,
    ## or the load and frame times with
    ## PERFORMANCE=1 ./project.sh e2e --project=performance --workers=1
    if [[ ! -f node_modules/playwright/package.json ]]; then
        echo "playwright is not installed, run ./project.sh start first"
        return 1
    fi

    ## the Yarn release the project uses, so an update of Yarn cannot leave
    ## a stale path here
    local yarn
    yarn=$(sed -n 's/^yarnPath: *//p' .yarnrc.yml)

    docker run --rm --init --ipc=host --network=host \
        --user "$PROJECT_UID:$PROJECT_GID" -e HOME=/tmp \
        -e CI="${CI:-}" -e PERFORMANCE="${PERFORMANCE:-}" -e NODE_NO_WARNINGS=1 \
        -e CHROMIUM=/usr/bin/chromium -v "$PWD:$PWD" -w "$PWD" \
        aljazmc/chromium-debian:156.0.8078.149-20261217@sha256:435ae0709b8bf63ac62d40412e1bccc0f486b3c1bbd599ee6229bd0c7e9ed9f0 \
        node "$yarn" e2e "$@"

}

node() {

if [[ ! -f package.json ]]; then

    docker compose run --rm node yarn init

else

    docker compose run --rm node yarn install

fi

docker compose run --rm node sh -c "printenv"

}

pytests() {

    ## Runs pytests.py (packages/*/tests/py/unit and the asset scripts' tests,
    ## packages/*/assets-scripts/*/tests/py) in the aljazmc images:
    ## ./project.sh pytests [image...], the two below without images. Blender's
    ## run inside Blender, so the tests that need bpy run there too.
    local images=("$@") image failed=()
    [[ ${#images[@]} -eq 0 ]] && images=(blender-debian fluidsynth-debian)

    for image in "${images[@]}"; do
        echo "### aljazmc/$image"
        if [[ "$image" == blender-* ]]; then
            command=(blender -b --factory-startup --python-exit-code 1 -P pytests.py --)
        else
            command=(python3 pytests.py)
        fi
        docker run --rm -e PYTHONDONTWRITEBYTECODE=1 -v "$PWD:$PWD:ro" -w "$PWD" \
            "aljazmc/$image" "${command[@]}" || failed+=("$image")
    done

    if [[ ${#failed[@]} -gt 0 ]]; then
        echo "### failed in: ${failed[*]}"
        return 1
    fi
    echo "### passed in: ${images[*]}"

}

start() {

    compose

    if [[ "$OSTYPE" == "linux-gnu"* ]]; then

        composehack

    fi

    node

    docker compose run --rm node yarn sp:hullbreach

}

usage() {

    echo "usage: ./project.sh clean [-n] | compose | composehack | e2e [args...] | node | pytests [image...] | start" >&2
    exit 1

}

## Runs one of the functions above, nothing else: ./project.sh <function> [args...]
case "${1:-}" in
    clean | compose | composehack | e2e | node | pytests | start) "$@" ;;
    *) usage ;;
esac
