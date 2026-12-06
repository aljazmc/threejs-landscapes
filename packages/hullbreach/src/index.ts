import * as THREE from "three";
import { Audio } from "./game/audio";
import { Lang } from "./game/lang";
import { Main } from "./game/main";
import * as Res from "./game/res";

/** Hull Breach: a first person shooter in three.js (see README.md). */
const root = document.getElementById("root");
if (root) {
    const main = new Main(root);
    // the e2e tests open the page with ?test to reach into the game
    if (new URLSearchParams(location.search).has("test"))
        Object.assign(window, {
            hullbreach: { main, Audio, Lang, Res, THREE },
        });
    void main.start();
}
