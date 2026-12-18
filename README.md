# threejs-landscapes

[![CI](https://github.com/aljazmc/threejs-landscapes/actions/workflows/ci.yml/badge.svg)](https://github.com/aljazmc/threejs-landscapes/actions/workflows/ci.yml)
[![Publish hullbreach](https://github.com/aljazmc/threejs-landscapes/actions/workflows/publish-hullbreach.yml/badge.svg)](https://github.com/aljazmc/threejs-landscapes/actions/workflows/publish-hullbreach.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![three.js 0.187](https://img.shields.io/badge/three.js-0.187-black?logo=threedotjs)](https://threejs.org/)
[![React Three Fiber](https://img.shields.io/badge/React%20Three%20Fiber-R3F-000000?logo=react&logoColor=61dafb)](https://r3f.docs.pmnd.rs/)
[![Blender](https://img.shields.io/badge/models-Blender-e87d0d?logo=blender&logoColor=white)](https://www.blender.org/)
[![FluidSynth](https://img.shields.io/badge/music-FluidSynth-2d6db5)](https://www.fluidsynth.org/)
[![NumPy](https://img.shields.io/badge/sounds-NumPy-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![TypeScript 7](https://img.shields.io/badge/TypeScript-7-3178c6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Yarn 4](https://img.shields.io/badge/Yarn-4-2c8ebb?logo=yarn&logoColor=white)](https://yarnpkg.com/)
[![Docker only](https://img.shields.io/badge/development-Docker%20only-2496ed?logo=docker&logoColor=white)](#requirements)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![ShellCheck](https://img.shields.io/badge/ShellCheck-checked-4eaa25?logo=gnubash&logoColor=white)](https://www.shellcheck.net/)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196?logo=conventionalcommits&logoColor=white)](https://www.conventionalcommits.org/)

[Hull Breach](https://aljazmc.github.io/hullbreach-preview/), a first person shooter in [three.js](https://threejs.org/), playable in the browser on desktops and phones, and a React Three Fiber starter. Every model, texture, sound and piece of music is made by the Blender, FluidSynth and Pillow scripts beside the code.

It is a Yarn monorepo and a scrapyard of experiments, for half-baked ideas, quirks and programming approaches, and to give scrapped assets another life. Each package in `packages/` is a static browser app, built with esbuild and published to its own `<package>-preview` repository on GitHub Pages together with its README, which is written for the people who play or use it.

## Packages

| Package                           | What it is                                                                                         | Live                                                                |
| --------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| [hullbreach](packages/hullbreach) | Hull Breach: a first person shooter in cyberpunk style, against ten alien boarders of a spaceship. | [hullbreach-preview](https://aljazmc.github.io/hullbreach-preview/) |
| [starter](packages/starter)       | A minimal React Three Fiber scene, the template for new packages. Not published.                   |                                                                     |

## Development

### Requirements

Only Docker and Bash. Node and Yarn run in the `aljazmc/node-debian` container, which `project.sh` sets up:

```sh
./project.sh start        # writes docker-compose.yml, installs the dependencies and serves the hullbreach production build
./project.sh clean [-n]   # removes the container, node_modules, yarn.lock, the builds, the caches and the generated docker-compose.yml, quietly (-n lists them only)
```

`docker-compose.yml` is generated and gitignored. On GNU/Linux, `start` also sets the container's user to yours so files it writes stay yours. Every Yarn command then runs as:

```sh
docker compose run --rm node yarn <script>
```

### Scripts

| Script                   | What it does                                                                                                                                                                         |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `s:<package>`            | development server                                                                                                                                                                   |
| `w:<package>`            | development server that rebuilds on changes                                                                                                                                          |
| `sp:<package>`           | production build, served                                                                                                                                                             |
| `b:<package>`, `b:all`   | development build into `packages/<package>/dist/`                                                                                                                                    |
| `bp:<package>`, `bp:all` | production build into `packages/<package>/dist/`                                                                                                                                     |
| `ct:<package>`, `ct:all` | type check                                                                                                                                                                           |
| `test`                   | the TypeScript unit tests in `packages/*/tests/ts/unit/**/*.test.ts`, run in Node                                                                                                    |
| `e2e`                    | the end-to-end tests in `packages/*/tests/ts/e2e/**/*.e2e.ts`, run with [Playwright](https://playwright.dev/) in Chromium against the development servers (`./project.sh e2e`)       |
| `perf`                   | the load and frame times of every package in Chromium, one at a time (`tests/e2e/performance.e2e.ts`), into `.cache/performance/`, and the checks in `tests/e2e/performance/`        |
| `lint`, `lint:w`         | lint and format check ([lintero](https://www.npmjs.com/package/@aljazmc/lintero) and [formatero](https://www.npmjs.com/package/@aljazmc/formatero)), and the same with fixes written |

The formatter, the linter, the test runner and the release tool (formatero, lintero, testero and monorepo) are developed in [aljazmc](https://github.com/aljazmc/aljazmc), a monorepo of dependency-free TypeScript tools.

The development builds bundle every dependency. The production builds leave out three.js (and React for starter) and load them from [esm.sh](https://esm.sh/) through the import map in each package's `src/prod/index.html`. When dependencies are updated, those pinned versions must match the root `resolutions`.

The unit tests import only modules that don't need the DOM. Neither they nor the end-to-end tests are type checked: the package tsconfigs include only `src`.

### End-to-end tests

The end-to-end tests need a browser, which the Node container doesn't have, so they run in `aljazmc/chromium-debian` or `aljazmc/chromium-alpine`, with the Chromium and Node of the image. `playwright.config.ts` starts each package's `s:<package>` development server on its own port (8101 and 8102), and the trace of a failed test is kept in `.cache/playwright/`.

Install the dependencies first, once (`./project.sh start` does it too, and then serves hullbreach):

```sh
./project.sh compose && ./project.sh composehack && ./project.sh node
```

`./project.sh e2e [args...]` runs `yarn e2e` in the Debian image and passes the arguments on to Playwright:

```sh
./project.sh e2e                                     # every package
./project.sh e2e --project=hullbreach                # one package
./project.sh e2e --project=hullbreach game.e2e.ts    # only the files that match
```

In the Alpine image, run the same without `project.sh`:

```sh
docker run --rm --init --ipc=host --network=host \
    --user "$(id -u):$(id -g)" -e HOME=/tmp -e NODE_NO_WARNINGS=1 \
    -e CHROMIUM=/usr/bin/chromium -v "$PWD:$PWD" -w "$PWD" \
    aljazmc/chromium-alpine:latest \
    node .yarn/releases/yarn-4.18.1.cjs e2e --project=hullbreach
```

`yarn perf` (`PERFORMANCE=1 ./project.sh e2e --project=performance --workers=1` from the host) measures each package after a warm-up: the time from the navigation to the first drawn frame, and the mean, 95th percentile and slowest frame times. WebGL runs on SwiftShader, on the CPU, so the game, which draws its menu at the high quality, takes about a second a frame there. The budgets only catch a page that stops loading or drawing; CI puts the table into the job summary and keeps the numbers as the `performance` artifact, to follow the trend. Two more checks run with it, one test a file in `tests/e2e/performance/`: the JavaScript heap of each package grows by at most 16 MB in the 15 seconds after its first frame, measured after a garbage collection, so nothing leaks frame by frame, and each package fetches every file once.

Besides what each package tests of itself, every package has the same end-to-end tests, one a file: `offline/loads-without-the-network.e2e.ts` refuses every request that doesn't go to its own server, as without a network, and checks that it draws its first frame without making any; `animation/draws-frame-after-frame.e2e.ts` counts the frames it asks for with `requestAnimationFrame` after the first; `animation/the-picture-moves.e2e.ts` takes two pictures of its WebGL canvas a while apart and checks that they differ. What they share is in `tests/e2e/helpers/page.ts`.

### Code style

TypeScript 7, strict, with `exactOptionalPropertyTypes`, `noUncheckedIndexedAccess` and `verbatimModuleSyntax`. 4 space indents, double quotes, semicolons, trailing commas and 80 columns (`formatero.config.ts`). Run `yarn lint:w` after every change and keep its fixes.

Each package's `tsconfig.json` extends the root one and keeps `"emitDeclarationOnly": true` and `"noEmit": false`, because TypeScript 7 refuses referenced composite projects that disable emitting (TS6310). Check the whole solution with `tsc -b` on the root.

### Python tests

Every test file holds one test, named for what it checks; related ones share a folder, and their common setup a helper beside them that is not named like a test.

Every package has its TypeScript unit tests in `tests/ts/unit/` and its end-to-end tests in `tests/ts/e2e/`. hullbreach's game rules, in the DOM-free `src/game/rules.ts`, have their tests in `tests/ts/unit/rules/`: the balance of the fight as claims about the numbers (no blow takes a quarter of the commando's health; the laser alone beats small and commando-sized aliens, a big one up close needs the grenade; headshots kill in at most half the shots; the commando outruns big aliens, not small ones; the blast fades to nothing at its radius…), and in `rules/plan/` how the alerted aliens split into rushers, ambushers and packs. A balance change that breaks one of them changes the design: change the test with it. Its Python tests are in suites: the package's own in `tests/py/unit/test_*.py`, and each tool folder of its asset scripts has its own, in `assets-scripts/<tool>/tests/py/` beside the tool's `scripts/`. There the helpers lie in `tests/py/` and the tests, one test a file, named for what they check, in `tests/py/tests/` and its subfolders (`exporters/`, `map/`, `sound/`…). The Python tests use `unittest` from the standard library and run on the host, not in the Node container:

```sh
python3 pytests.py [package | package/tool ...]                                       # skips the tests that need Blender
blender -b --factory-startup --python-exit-code 1 -P pytests.py -- [package...]       # all of them
./project.sh pytests [image...]                                                       # in the aljazmc/* Docker images
cd packages/hullbreach/assets-scripts/fluidsynth && python3 -m unittest discover tests/py -p test_key_names.py   # one test
```

CI runs only `python3 pytests.py` with numpy and Pillow, with no Blender or FluidSynth on the runner. `./project.sh pytests` runs them all in `aljazmc/blender-debian` (inside Blender), and in `fluidsynth-debian` (with its Python, skipping the Blender tests). `pytests.py` runs each suite in a process of its own, because their helpers share module names (`projects`…).

| Suite                 | Folder                                     | Checks                                                                                                                                                                                                                                                              | Needs                        |
| --------------------- | ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| hullbreach/blender    | `assets-scripts/blender/tests/py/tests`    | no script imports another, and the copies of a function are alike; the level (walled in, props on floor, every alien and doorway reachable, the committed map); the projects and their files; in Blender, every project builds its sheet or a model of valid meshes | Blender for `scenes/`        |
| hullbreach/fluidsynth | `assets-scripts/fluidsynth/tests/py/tests` | no script imports another, and the copies of a function are alike; the synthesis; keys, chords and valid MIDI; every effect clean and byte for byte its committed WAV, the music's OGG and MP3                                                                      | numpy                        |
| hullbreach/pillow     | `assets-scripts/pillow/tests/py/tests`     | the committed font has every added letter inside its atlas; how `font.py` composes accents, ogonek and stroke, and extends a test font                                                                                                                              | Pillow, but for `committed/` |
| starter               | `tests/py/unit`                            | the package is wired into the monorepo; it reads its own folder name, so a copy of the starter passes too                                                                                                                                                           | —                            |

### Script checks

The shell and Python scripts are checked in CI with [ShellCheck](https://www.shellcheck.net/) and [Ruff](https://docs.astral.sh/ruff/) (`ruff.toml`: pyflakes, pycodestyle errors, sorted imports and bugbear, no line length). Neither runs in the Node container; run them from the repository root in `aljazmc/actions-debian`, which has both, Ruff in the version CI pins:

```sh
docker run --rm -v "$PWD:/w" -w /w --entrypoint shellcheck aljazmc/actions-debian:13.8-20261217 -x $(git ls-files '*.sh')
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/w" -w /w --entrypoint ruff aljazmc/actions-debian:13.8-20261217 check .   # --fix to fix
```

`tests/sh/wrong-input.sh`, also run in CI, is a table of wrong and missing arguments to the root `project.sh`, hullbreach's `project.sh` and `pytests.py`, each with the exit code and the message it must end with. The commands that would need Blender or FluidSynth run with a `PATH` without them, so nothing is built, fetched or rendered. The root `project.sh` runs only its own functions (`clean`, `compose`, `composehack`, `e2e`, `node`, `pytests`, `start`) and prints its usage otherwise. Its `clean` works in its own repository whichever directory it runs from, and removes only files git ignores and does not track (never `.env`, `.secrets`, a committed file or the shared image), and prints nothing unless something fails; `tests/sh/project/clean/` checks that in a throwaway repository, a test a file.

`.github/test_per_fix.sh`, run by the `fixes` job of CI, checks that every `fix:` commit since 4 December 2026 changes a file in a `tests/` folder, the root's or a package's: the test that fails without the fix. Dependabot's `fix(deps):` updates are left out. Its own tests are in `tests/sh/github/test_per_fix/`, one a file, each in a throwaway git repository (`tests/sh/helpers/history.sh`), and CI runs every `tests/sh/**/test_*.sh` and `packages/*/tests/sh/test_*.sh`.

hullbreach's `project.sh` has its own tests in `packages/hullbreach/tests/sh/` (`test_graphics.sh`, `test_audio.sh`, `test_font.sh`, `test_usage.sh`), as in the aljazmc/blender-scripts and fluidsynth-scripts repos: `lib.sh` copies `project.sh` into a sandbox with a few fake projects and puts stand-ins for `blender`, `python3`, `fluidsynth` and `ffmpeg` (`fake/`) on the `PATH`, which only log their calls. The tests check which exporter runs for each project, in what order, that a failed export stops it, and that it refuses to start without a tool or Python module. Run one with `bash packages/hullbreach/tests/sh/test_audio.sh`.

### Generated files

Generated files are committed. Rebuild them on the host (not in Docker) with each package's scripts, and edit the scripts, never their output. A package keeps all of its asset scripts itself, so changing the assets of one never touches another. hullbreach keeps them all in `assets-scripts/`, one folder a tool, each with its `scripts/` and their `tests/`: `blender/scripts/` and `fluidsynth/scripts/` hold the exporters, the level layout and one project directory per asset, and `pillow/scripts/` the font script. Its [`./project.sh`](packages/hullbreach/project.sh) runs them.

Every script stands on its own, as in the aljazmc/blender-scripts and fluidsynth-scripts repos: it never imports another one, but carries its own copy of the helpers it needs, so changing one asset can't change another. A project's script defines `<name>()`, which builds the asset, and `load_project(target)`, which the exporters call; `blender -P assets-scripts/blender/scripts/<theme>-<name>/<name>.py` shows a model or sheet in Blender. Change a helper that others have a copy of in every copy: `test_copies_of_a_function_are_alike.py` fails until they are the same again.

| Package    | Command                        | Needs                                 | Makes                                                                                                                                            |
| ---------- | ------------------------------ | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| hullbreach | `./project.sh graphics`        | Blender                               | `src/res`: the map from the package's layout module, the textures and GLB models from `assets-scripts/blender/scripts/<theme>-<name>/<name>.py`  |
| hullbreach | `./project.sh audio`           | Python with numpy, FluidSynth, ffmpeg | `src/res`: the sound effects and music from `assets-scripts/fluidsynth/scripts/<theme>-<name>/` (WAV effects; OGG and MP3 music, MP3 for Safari) |
| hullbreach | `./project.sh font <font.fnt>` | Python with Pillow                    | `src/res/shooter-font.*` from `assets-scripts/pillow/scripts/font.py`: Pixel Operator with č, š, ž, ą, ł…                                        |

### Layout

```
packages/<package>/
├── src/index.html        development page
├── src/prod/index.html   production page with the esm.sh import map
├── src/index.css
├── src/…                 the app (hullbreach: src/game/, generated src/res/)
├── tests/ts/unit/        TypeScript tests of the DOM-free modules, run by testero in Node
├── tests/ts/e2e/         end-to-end tests of the app in Chromium, run by Playwright
├── tests/py/unit/        Python tests of the package (starter), run by pytests.py
├── README.md             for players and users, published with the app
└── LICENSE             (hullbreach; starter uses the root one)

packages/hullbreach/
├── project.sh            graphics | audio | font <font.fnt>: rebuilds src/res
└── assets-scripts/      one folder a tool, each with scripts/ and tests/py/
    ├── blender/
    │   ├── scripts/      export*.py, saveblend.py, shipmap.py and one shooter-<name>/ per model or texture
    │   └── tests/py/     helpers (blender.py, map_file.py, projects.py, scripts.py) and tests/{exporters,map,models,projects,scenes,sheets}/test_*.py
    ├── fluidsynth/
    │   ├── scripts/      export.py and one shooter-<name>/ per sound effect or piece of music
    │   └── tests/py/     helpers (projects.py, scripts.py, sounds.py, midi_reader.py) and tests/{exporters,projects,song,sound,sounds}/test_*.py
    └── pillow/
        ├── scripts/      font.py
        └── tests/py/     helpers (font_file.py, load_font.py) and tests/{committed,compose}/test_*.py
```

[`CLAUDE.md`](CLAUDE.md) describes every package's modules in detail.

## Releases

Commits follow [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`). Don't bump versions or write `version:` commits by hand.

1. **CI** ([`ci.yml`](.github/workflows/ci.yml)) checks the shell and Python scripts with ShellCheck and Ruff and runs the lightweight Python tests (`python3 pytests.py` with numpy: the Blender tests skip, and nothing is rendered or played) and `tests/sh/wrong-input.sh`, then runs `ct:all` and `b:all` on Node 24, 25 and 26 for every push and pull request to `main`, and `lint`, `test`, `e2e` and `perf` on Node 26.
2. On a push to `main`, the Node 26 run versions every package changed since its last version, and the root, with [`@aljazmc/monorepo`](https://www.npmjs.com/package/@aljazmc/monorepo) (`monorepo.config.ts`; a `refactor` releases a patch). It commits and tags each one as `@aljazmc/<package>@<version>` and pushes them. Then it makes a GitHub release of the last tag of each package that has none yet, with notes from the conventional commits since the tag before that changed the package, by kind, and a link to its preview ([`.github/scripts/release.ts`](.github/scripts/release.ts), tested in `.github/scripts/tests/`).
3. For every package whose new version isn't tagged in its preview repository yet, it starts `publish-<package>.yml`. That workflow builds the tag with `bp:<package>`, checks the build, and commits `dist/` with the README and LICENSE onto the history of `aljazmc/<package>-preview` as tag `v<version>`, where GitHub Pages serves it ([`.github/actions/preview`](.github/actions/preview/action.yml)), so every published version stays there. Pushing there needs the `GH_TOKEN` secret.

A publish can also be started by hand from the Actions tab, with a version (empty for the branch) and `force` to publish again a version that is already there, as a new commit with the tag moved to it.

[Dependabot](.github/dependabot.yml) proposes weekly updates of the GitHub Actions (`ci:` commits, no release) and of the npm dependencies (`build:` for development ones, no release; `fix:` for runtime ones, a patch). three.js, React, their types, esbuild and unrs-resolver are left out: they are pinned in the root `resolutions` and in the esm.sh import maps, which have to be updated by hand together.

## Troubleshooting

| What you see                                                                                                                           | Why                                                                                                                                       | What to do                                                                                      |
| -------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `docker compose run` says `no configuration file provided: not found`                                                                  | `docker-compose.yml` is generated by `./project.sh start` and gitignored, so a fresh clone or `./project.sh clean` leaves none            | `./project.sh start`, or `./project.sh compose` and, on GNU/Linux, `./project.sh composehack`   |
| `node_modules`, `dist` or `.yarn` belong to root, and Yarn fails with `EACCES`                                                         | `docker-compose.yml` was written without the user line, by `./project.sh compose` alone or not on GNU/Linux, so the container ran as root | `sudo chown -R "$(id -u):$(id -g)" .`, then `./project.sh composehack`                          |
| The container runs an old image or settings after `git pull`                                                                           | `docker-compose.yml` is written once and kept, so a newer `project.sh` does not reach it                                                  | `./project.sh clean`, then `./project.sh start`                                                 |
| `docker compose run --rm node yarn e2e` fails with `Executable doesn't exist`                                                          | The Node container has no browsers                                                                                                        | `./project.sh e2e [args...]`, which runs in `chromium-debian`                                   |
| `./project.sh e2e` says `playwright is not installed`                                                                                  | The dependencies are not installed yet, and the version of the Playwright image is read from `node_modules`                               | `./project.sh start` first                                                                      |
| A production build (`sp:<package>`, the previews) shows a blank page or errors about three or React, while the development build works | The esm.sh versions in `src/prod/index.html` no longer match the root `resolutions`, often after updating a dependency                    | Change both together; starter's `html.test.ts` (`yarn test`) shows which one differs            |
| `blender is required. Exiting...`, or the same for `fluidsynth`, `ffmpeg` or `python3 with numpy`                                      | The asset scripts run on the host, not in the Node container                                                                              | Install the tool on the host, or run in the `aljazmc/blender-*` and `fluidsynth-*` images       |
| The game takes about a second a frame in `yarn perf` or in CI                                                                          | Chromium draws WebGL with SwiftShader on the CPU there, and the menus use the high quality                                                | Nothing; compare with earlier runs, the budgets only catch a page that stops loading or drawing |
| A Playwright test fails with `Cannot use 'import.meta' outside a module`                                                               | Playwright loads the tests as CommonJS, as the root `package.json` sets no `"type": "module"`                                             | Use `process.cwd()` (the root) instead of `import.meta.dirname`                                 |

For a problem in the game itself, see [its README](packages/hullbreach/README.md#troubleshooting). Anything else: [open an issue](https://github.com/aljazmc/threejs-landscapes/issues).

## License

[MIT](LICENSE). Each package's README has the details.

- **Generated assets.** Every model, texture, sprite sheet, sound effect and piece of music of hullbreach are made by the scripts in this repository and are under the same MIT License. Blender (GNU GPL), FluidSynth (GNU LGPL 2.1+), NumPy (BSD 3-Clause), Pillow (MIT-CMU) and FFmpeg (LGPL or GPL) make them and put no terms of their own on their output. The music is rendered through the FluidR3_GM soundfont by Frank Wen, which is under the MIT License.
- **Fonts.** Pixel Operator in hullbreach is CC0 1.0, as its LICENSE file says.
- **Libraries.** three.js, React and React Three Fiber are under the MIT License.
