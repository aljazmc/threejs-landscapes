import * as Ui from "./ui";

// touchscreens, in the 960x540 coordinates of the HUD
/** Radians per HUD pixel a finger drags on the right half. */
export const TOUCH_LOOK_SPEED = 0.006;
/** How far the joystick's knob goes from where the thumb landed. */
export const STICK_RADIUS = 70;
export const STICK_DEAD_ZONE = 0.15;
/** Where the joystick waits for the thumb. */
export const STICK_HOME = { x: 170, y: Ui.HEIGHT - 205 };
export const FIRE_BUTTON = { x: Ui.WIDTH - 110, y: Ui.HEIGHT - 205, r: 56 };
export const PAUSE_BUTTON = { x: Ui.WIDTH / 2 - 26, y: 8, w: 52, h: 36 };

const W = Ui.WIDTH;
const H = Ui.HEIGHT;

/** Whether (x, y) is on the pause button. */
export function onPauseButton(x: number, y: number): boolean {
    const p = PAUSE_BUTTON;
    return x >= p.x && x < p.x + p.w && y >= p.y && y < p.y + p.h;
}

/** Whether (x, y) is on the fire button, or a bit around it. */
export function onFireButton(x: number, y: number): boolean {
    const f = FIRE_BUTTON;
    return Math.hypot(x - f.x, y - f.y) <= f.r * 1.25;
}

/** The left (0) or right (1) weapon panel of the HUD at (x, y), or -1. */
export function weaponPanelAt(x: number, y: number): number {
    for (let i = 0; i < 2; i++) {
        const px = W - 280 + i * 136;
        if (x >= px && x < px + 124 && y >= H - 102 && y < H - 26) return i;
    }
    return -1;
}
