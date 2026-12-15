import * as THREE from "three";
import type { Light, LightPool } from "../lights";

/** Lamps under the ship's ceilings and the glow of the big machines. */
export function placeShipLights(pool: LightPool): void {
    const light = (
        x: number,
        y: number,
        z: number,
        color: number,
        power = 1.0,
    ): Light =>
        pool.add({
            x,
            y,
            z,
            color: new THREE.Color(color).multiplyScalar(power),
            constant: 0.5,
            linear: 0.15,
            quadratic: 0.22,
        });
    // engine room: amber work lights high up, the reactor's cyan core
    for (const x of [5.5, 11.5, 17.5])
        for (const y of [4.5, 10.5, 16.5])
            if (!(x === 11.5 && y === 10.5)) light(x, y, 5.5, 0xffa040, 1.6);
    light(13, 10.5, 2.8, 0x40e8ff, 3.0);
    light(3, 16, 2.5, 0xff3030, 1.4); // the pods' warning lights
    // hallway: cool white lamps, every other one with a magenta tint
    let i = 0;
    for (let x = 26; x < 63; x += 4)
        light(x, 10.5, 2.6, i++ % 2 === 0 ? 0xc8dcff : 0xff60e0, 1.1);
    // cabins: a dim violet lamp each
    for (let k = 0; k < 10; k++) {
        light(25.5 + 4 * k, 5.5, 2.6, 0xb070ff, 0.8);
        light(25.5 + 4 * k, 15.5, 2.6, 0xb070ff, 0.8);
    }
    // control room: cyan over the consoles, white at the helm, starlight
    for (const x of [67.0, 74.0])
        for (const y of [5.5, 15.5]) light(x, y, 4.0, 0x40d8ff, 1.3);
    light(71, 10.5, 2.5, 0x60f0ff, 1.2); // the star map
    light(79, 10.5, 3.8, 0xe0ecff, 1.2);
}
