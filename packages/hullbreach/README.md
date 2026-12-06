# Hull Breach

[![Play](https://img.shields.io/badge/play-in%20the%20browser-c2185b?logo=googlechrome&logoColor=white)](https://aljazmc.github.io/hullbreach-preview/)
[![Version](https://img.shields.io/github/package-json/v/aljazmc/threejs-landscapes?filename=packages%2Fhullbreach%2Fpackage.json&label=version&color=0a7bbb)](https://github.com/aljazmc/threejs-landscapes/tags)
[![Publish](https://github.com/aljazmc/threejs-landscapes/actions/workflows/publish-hullbreach.yml/badge.svg)](https://github.com/aljazmc/threejs-landscapes/actions/workflows/publish-hullbreach.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![three.js 0.187](https://img.shields.io/badge/three.js-0.187-black?logo=threedotjs)](https://threejs.org/)
[![Touch](https://img.shields.io/badge/touch-ready-4caf50)](#touchscreens)
[![Blender](https://img.shields.io/badge/models-Blender-e87d0d?logo=blender&logoColor=white)](https://www.blender.org/)
[![FluidSynth](https://img.shields.io/badge/music-FluidSynth-2d6db5)](https://www.fluidsynth.org/)
[![NumPy](https://img.shields.io/badge/sounds-NumPy-013243?logo=numpy&logoColor=white)](https://numpy.org/)

A small first person shooter in cyberpunk style. As one of two space commandos, you clear a spaceship of alien boarders, three waves of ten, each tougher than the last. It runs in the browser on desktops, phones and tablets.

**[Play Hull Breach](https://aljazmc.github.io/hullbreach-preview/)** · [Source code](https://github.com/aljazmc/threejs-landscapes/tree/main/packages/hullbreach)

## The boarding

_Play_ starts with the choice of the commando: the quick ranger or the sturdy breacher, each with his own two guns.

|              | Ranger                        | Breacher                     | Aliens (one of the commando's size)   |
| ------------ | ----------------------------- | ---------------------------- | ------------------------------------- |
| health       | 500                           | 650                          | 300                                   |
| moving speed | 4 m/s                         | 3.4 m/s                      | 4 m/s                                 |
| attack       | laser gun or grenade launcher | rail gun or grenade launcher | claws, 30 damage, at most every 1.2 s |

| Weapon                        | Damage | Between shots | Hits                                                                                                    |
| ----------------------------- | ------ | ------------- | ------------------------------------------------------------------------------------------------------- |
| 1 laser gun (ranger)          | 30     | 0.5 s         | only the first alien in the line of fire                                                                |
| 1 rail gun (breacher)         | 60     | 1 s           | every alien in the line of fire, up to the first wall                                                   |
| 2 grenade launcher (ranger)   | 500    | 3 s           | where the grenade hits: the alien hit takes all 500, every other alien within 9 m less, by its distance |
| 2 grenade launcher (breacher) | 400    | 2 s           | lighter grenades: the alien hit takes all 400, every other alien within 6.3 m less, by its distance     |

A hit in the head does three times the damage. Small aliens are quicker and weaker, big ones slower and stronger.

| Level | Aliens' health | Their blows | Their pace |
| ----- | -------------- | ----------- | ---------- |
| 1     | as above       | as above    | as above   |
| 2     | × 1.2          | × 1.1       | × 1.05     |
| 3     | × 1.4          | × 1.2       | × 1.1      |

Clearing the ship of a wave plays a fanfare, and Enter (or a tap) brings the next wave aboard; clearing the third wins the game.

The main menu has _Play_, _Save_, _Load_ and _Language_ (English, Deutsch, Polski, Slovenščina). The saved game, with its commando and level, and the language are kept in the browser's local storage.

Every text the game shows is a row of `src/game/lang.ts`, looked up by its English wording, with its German, Polish and Slovenian; `{0}`, `{1}`… stand for the values put in. Its tests (`tests/ts/unit/lang/`, `tests/ts/e2e/language/`) fail on a text shown but missing from the table, a row no longer used, a translation with other values than its English, a letter the HUD's pixel font lacks, English left on a screen in another language, and a text outside the view.

## Keyboard and mouse

| Mouse / key         | Action                                                 |
| ------------------- | ------------------------------------------------------ |
| mouse               | look around (click into the view to capture the mouse) |
| W A S D, arrow keys | move                                                   |
| Space, left click   | fire (hold to keep firing)                             |
| 1, 2                | laser gun or rail gun, grenade launcher                |
| Esc                 | pause to the main menu                                 |
| Enter               | the next level, after a level is cleared               |
| Enter, Esc          | back to the main menu after the end of a game          |
| ← →, Tab, mouse     | pick a commando; Enter, Space or a click starts        |

## Touchscreens

| Touch               | Action                                                                           |
| ------------------- | -------------------------------------------------------------------------------- |
| menu items          | tap to choose                                                                    |
| left half           | a joystick where the thumb lands: walk in any direction, slower when tilted less |
| right half          | drag to aim                                                                      |
| FIRE button         | fire (hold to keep firing)                                                       |
| the weapon panels   | tap to choose the laser gun (or rail gun) or the grenade launcher                |
| II at the top       | pause to the main menu                                                           |
| a commando's card   | tap to start with him                                                            |
| anywhere, game over | tap for the next level, or to return to the main menu                            |

Tips for phones and tablets:

- **Play sideways.** The view is 16:9. When you tap _Play_, the game goes fullscreen and locks to landscape where the browser allows it (Chrome and Firefox on Android, Safari on the iPad). iPhones can't open web pages fullscreen, so there the game stays in the page: turn the phone sideways yourself, and hide Safari's toolbar (the page menu in the address bar) for more room.
- **Sound starts with your first touch.** Browsers play sound only after you have used the page, and Safari on iOS only once you lift your finger. If there's no sound, tap the menu once more and check that the silent switch is off.
- **Two thumbs at once.** Keep your left thumb on the joystick while your right thumb aims or holds FIRE. Only the first finger on the left half steers, so a second finger there aims instead.
- **The grenade launcher is slow.** It reloads for 3 s (2 s for the breacher), so fire it at aliens that are close together and switch back to the laser gun or the rail gun while it reloads.
- **Line them up.** The breacher's rail gun goes through every alien in its line: wait for a charging pack to come at you in a row.
- **Lighter graphics.** Touch devices start with the low quality setting (fewer lights and pixels, no multisampling), so the game runs smoothly on phones. Other devices switch to it by themselves when the game runs slowly.
- **Mixing inputs works.** On a tablet with a keyboard or mouse, the touch controls hide as soon as you use the keys or mouse, and come back with the next touch.

## Troubleshooting

| What you see                    | What to do                                                                                                                                                        |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A black or empty page           | The game needs WebGL 2. Update the browser, and turn hardware acceleration on in its settings if it is off.                                                       |
| The mouse doesn't turn the view | Click into the view: the browser captures the mouse only after a click. Esc lets it go and pauses the game.                                                       |
| No sound                        | Browsers play sound only after you have pressed a key, clicked or touched the page. Do that once, and check the tab is not muted.                                 |
| _Load_ finds no saved game      | Saves are kept in the browser's local storage, which a private window or clearing the site data throws away, and which is not shared between browsers or devices. |
| It runs slowly                  | The game switches to the low quality by itself after a few seconds of slow play. Make the window smaller or close other tabs if it is still slow.                 |

## Credits

Every model, texture, sound and piece of music is generated by the game's own Blender and FluidSynth scripts, which are in the [source code](https://github.com/aljazmc/threejs-landscapes/tree/main/packages/hullbreach). The texts use a bitmap font made from Pixel Operator by Jayvee Enaguas (CC0), extended with letters such as č, š, ž, ą and ł. Built with [three.js](https://threejs.org/).

## License

The code is [MIT](LICENSE). Every model, texture, sprite sheet, sound effect and piece of music in `res/` is a generated asset: the game's Blender, NumPy and FluidSynth scripts in the [source code](https://github.com/aljazmc/threejs-landscapes/tree/main/packages/hullbreach) make all of them, nothing is drawn or recorded by hand, and they are released with the scripts under the same MIT License. They are made by tools that put no terms of their own on what they make:

- [Blender](https://www.blender.org/about/license/) renders the models and textures; it is GNU GPL software, and the GPL does not apply to what you make with it.
- [FluidSynth](https://www.fluidsynth.org/) renders the music (GNU LGPL 2.1 or later) through the [FluidR3_GM](https://packages.debian.org/stable/fluid-soundfont-gm) soundfont by Frank Wen, which is under the MIT License.
- [NumPy](https://numpy.org/doc/stable/license.html) synthesises the sound effects (BSD 3-Clause), and [FFmpeg](https://ffmpeg.org/legal.html) encodes the OGG, WAV and MP3 files (GNU LGPL or GPL, depending on the build).
- [three.js](https://github.com/mrdoob/three.js/blob/dev/LICENSE) runs the game; it is under the MIT License and loaded from [esm.sh](https://esm.sh/).

The bitmap font (`res/shooter-font.*`) is generated too: a [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) script (MIT-CMU license) renders it from Pixel Operator by Jayvee Enaguas, which is dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), and adds letters such as č, š, ž, ą and ł. See the [LICENSE](LICENSE).
