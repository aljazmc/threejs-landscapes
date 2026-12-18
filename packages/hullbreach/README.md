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

A small first-person shooter in a cyberpunk style. As one of two space commandos, you clear a spaceship of alien boarders: three waves of ten, each tougher than the last. The game runs in the browser on desktops, phones and tablets.

**[Play Hull Breach](https://aljazmc.github.io/hullbreach-preview/)** · [Source code](https://github.com/aljazmc/threejs-landscapes/tree/main/packages/hullbreach)

## The boarding

_Play_ begins with the choice of commando: the agile ranger or the sturdy breacher, each equipped with two weapons.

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

A head hit deals three times the damage. Small aliens are faster and weaker, large ones slower and stronger.

| Level | Aliens' health | Their blows | Their pace |
| ----- | -------------- | ----------- | ---------- |
| 1     | as above       | as above    | as above   |
| 2     | × 1.2          | × 1.1       | × 1.05     |
| 3     | × 1.4          | × 1.2       | × 1.1      |

Clearing a wave from the ship plays a fanfare, and Enter (or a tap) brings the next wave aboard; clearing the third wave wins the game.

The main menu has _Play_, _Save_, _Load_ and _Language_ (English, Deutsch, Polski, Slovenščina). The saved game, including its commando and level, and the chosen language are stored in the browser's local storage.

Every text the game displays is a row of `src/game/lang.ts`, looked up by its English wording and accompanied by its German, Polish and Slovenian translations; `{0}`, `{1}`… stand for inserted values. The tests (`tests/ts/unit/lang/`, `tests/ts/e2e/language/`) fail on a displayed text that is missing from the table, an unused row, a translation whose placeholders differ from the English, a letter that the HUD's pixel font lacks, English text left on a screen in another language, and text outside the view.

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
| a commando's card   | tap to start with that commando                                                  |
| anywhere, game over | tap for the next level, or to return to the main menu                            |

Tips for phones and tablets:

- **Play in landscape.** The view is 16:9. When you tap _Play_, the game switches to fullscreen and locks to landscape where the browser allows it (Chrome and Firefox on Android, Safari on the iPad). iPhones cannot display web pages in fullscreen, so there the game remains in the page: rotate the phone manually, and hide Safari's toolbar (the page menu in the address bar) for more room.
- **Sound starts with your first touch.** Browsers play sound only after you have interacted with the page, and Safari on iOS only once you lift your finger. If there is no sound, tap the menu once more and check that the silent switch is off.
- **Use both thumbs.** Keep your left thumb on the joystick while your right thumb aims or holds FIRE. Only the first finger on the left half steers, so a second finger there aims instead.
- **The grenade launcher is slow.** It takes 3 s to reload (2 s for the breacher), so fire it at aliens grouped closely together, and switch back to the laser gun or the rail gun while it reloads.
- **Line them up.** The breacher's rail gun pierces every alien in its line of fire: wait for a charging pack to approach in a row.
- **Lighter graphics.** Touch devices start with the low quality setting (fewer lights and pixels, no multisampling), so the game runs smoothly on phones. Other devices switch to it automatically when the game runs slowly.
- **Inputs can be mixed.** On a tablet with a keyboard or mouse, the touch controls disappear as soon as you use the keys or mouse, and reappear with the next touch.

## Troubleshooting

| Symptom                          | Solution                                                                                                                                                       |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A black or empty page            | The game needs WebGL 2. Update the browser, and turn hardware acceleration on in its settings if it is off.                                                    |
| The mouse does not turn the view | Click into the view: the browser captures the mouse only after a click. Esc releases it and pauses the game.                                                   |
| No sound                         | Browsers play sound only after you have pressed a key, clicked or touched the page. Do so once, and check that the tab is not muted.                           |
| _Load_ finds no saved game       | Saves are kept in the browser's local storage, which a private window or clearing the site data discards, and which is not shared between browsers or devices. |
| It runs slowly                   | The game switches to low quality automatically after a few seconds of slow play. If it remains slow, reduce the window size or close other tabs.               |

## Credits

Every model, texture, sound and piece of music is generated by the game's own Blender, NumPy and FluidSynth scripts, which are included in the [source code](https://github.com/aljazmc/threejs-landscapes/tree/main/packages/hullbreach). The text uses a bitmap font derived from Pixel Operator by Jayvee Enaguas (CC0), extended with letters such as č, š, ž, ą and ł. Built with [three.js](https://threejs.org/).

## License

The code is released under the [MIT License](LICENSE). Every model, texture, sprite sheet, sound effect and piece of music in `res/` is a generated asset: the game's Blender, NumPy and FluidSynth scripts in the [source code](https://github.com/aljazmc/threejs-landscapes/tree/main/packages/hullbreach) produce all of them; nothing is drawn or recorded manually, and they are released together with the scripts under the same MIT License. They are produced by tools that impose no terms of their own on their output:

- [Blender](https://www.blender.org/about/license/) renders the models and textures; it is GNU GPL software, and the GPL does not apply to its output.
- [FluidSynth](https://www.fluidsynth.org/) renders the music (GNU LGPL 2.1 or later) through the [FluidR3_GM](https://packages.debian.org/stable/fluid-soundfont-gm) soundfont by Frank Wen, which is under the MIT License.
- [NumPy](https://numpy.org/doc/stable/license.html) synthesizes the sound effects (BSD 3-Clause), and [FFmpeg](https://ffmpeg.org/legal.html) encodes the OGG, WAV and MP3 files (GNU LGPL or GPL, depending on the build).
- [three.js](https://github.com/mrdoob/three.js/blob/dev/LICENSE) runs the game; it is under the MIT License and loaded from [esm.sh](https://esm.sh/).

The bitmap font (`res/shooter-font.*`) is also generated: a [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) script (MIT-CMU license) renders it from Pixel Operator by Jayvee Enaguas, which is dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), and adds letters such as č, š, ž, ą and ł. See the [LICENSE](LICENSE).
