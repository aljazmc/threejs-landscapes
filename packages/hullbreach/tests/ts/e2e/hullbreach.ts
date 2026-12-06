import { expect, type Page } from "playwright/test";
import { ready } from "../../../../../tests/e2e/helpers/page.ts";

/**
 * What the e2e tests of the game share: the page opened with ?test, which
 * puts the game where they reach it (window.hullbreach, see src/index.ts),
 * and the game run by the test instead of by the browser's frames, in steps
 * of game time, drawn only when a test asks: on the software WebGL of a
 * container a frame takes about a second. Not a test itself: Playwright
 * runs only *.e2e.ts.
 */

/**
 * A part of the game as a test reaches into it, private members and all:
 * unchecked, as the game's private parts are not in its types (and the
 * e2e tests are not type-checked).
 */
// biome-ignore lint/suspicious/noExplicitAny: the tests reach into the game's private parts
export type Part = any;

/** The window of a page opened with ?test: src/index.ts puts the game there. */
export interface Hooked {
    hullbreach: {
        main: Part;
        Audio: Part;
        Lang: Part;
        /** German, Polish and Slovenian, by the English text (lang.ts). */
        TEXTS: Record<string, [string, string, string]>;
        /** The HUD's drawing, with written, the texts drawn while it is an array. */
        Ui: Part;
        Res: Part;
        THREE: Part;
        /** The sound effects noted since listen(). */
        played: string[];
    };
}

/** The 960x540 view the game's HUD is laid out in. */
export const WIDTH = 960;
export const HEIGHT = 540;

/**
 * Opens the game in a window of that size, waits for the main menu and
 * stops the browser's frames: from then on the test runs the game.
 */
export async function open(page: Page, width = WIDTH, height = HEIGHT) {
    await page.setViewportSize({ width, height });
    await page.goto("/?test");
    await ready(page, "hullbreach");
    // the HUD is drawn on already while loading: wait for the menu
    await page.waitForFunction(
        () => (window as unknown as Hooked).hullbreach.main.screen !== null,
    );
    await page.evaluate(() => {
        const { main } = (window as unknown as Hooked).hullbreach;
        main.renderer.setAnimationLoop(null);
    });
}

/**
 * Runs the shown screen for that many seconds of game time, in steps of
 * dt, with the input of the step before as the game's frames would.
 */
export async function step(page: Page, seconds: number, dt = 1 / 30) {
    await page.evaluate(
        ([seconds, dt]) => {
            const { main } = (window as unknown as Hooked).hullbreach;
            for (let t = 0; t < seconds - 1e-9; t += dt) {
                main.screen.update(dt);
                main.input.endFrame();
            }
        },
        [seconds, dt],
    );
}

/** Draws a frame of the shown screen, the view and the HUD over it. */
export async function draw(page: Page) {
    await page.evaluate(() => {
        const { main } = (window as unknown as Hooked).hullbreach;
        main.last = performance.now();
        main.frame(main.last);
    });
}

/** The name of the shown screen's class: Menu, CommandoMenu or Game. */
export function screen(page: Page): Promise<string> {
    return page.evaluate(
        () =>
            (window as unknown as Hooked).hullbreach.main.screen.constructor
                .name,
    );
}

/** Waits until the shown screen is of that class. */
export async function shows(page: Page, name: string) {
    await expect.poll(() => screen(page)).toBe(name);
}

/** The choice of the commando, opened from the main menu's Play. */
export async function chooser(page: Page) {
    await page.evaluate(() =>
        (window as unknown as Hooked).hullbreach.main.play(),
    );
    await shows(page, "CommandoMenu");
    await step(page, 0.1);
}

/**
 * A new game with a commando at a level (indexes from 0), shown, its
 * aliens as the ship's layout puts them.
 */
export async function newGame(page: Page, commando = 0, level = 0) {
    await page.evaluate(
        ([commando, level]) =>
            (window as unknown as Hooked).hullbreach.main.newGame(
                commando,
                level,
            ),
        [commando, level],
    );
    await shows(page, "Game");
}

/** Where a point of the HUD's 960x540 view is in the window. */
export async function toWindow(page: Page, x: number, y: number) {
    const box = await page.locator("#root > .stage").boundingBox();
    if (!box) throw new Error("the stage has no box");
    return {
        x: box.x + (x / WIDTH) * box.width,
        y: box.y + (y / HEIGHT) * box.height,
    };
}

/**
 * The sound effects played from now on, by name, in window.played: the
 * game's Audio.play() is wrapped to note them.
 */
export async function listen(page: Page) {
    await page.evaluate(() => {
        const hullbreach = (window as unknown as Hooked).hullbreach;
        const played: string[] = [];
        hullbreach.played = played;
        const play = hullbreach.Audio.play.bind(hullbreach.Audio);
        hullbreach.Audio.play = (name: string, volume = 1) => {
            played.push(name);
            play(name, volume);
        };
    });
}

/** The sound effects played since listen(). */
export function played(page: Page): Promise<string[]> {
    return page.evaluate(() => [
        ...(window as unknown as Hooked).hullbreach.played,
    ]);
}

/** An alien a test fights: its species, how far ahead it stands (m), and how far to the side. */
export interface Foe {
    species: number;
    distance: number;
    across?: number;
}

/**
 * Clears the game's ship but for one alien of each species asked for: the
 * commando is put where a straight way at least that long lies ahead of
 * him, looking along it, and each alien that far ahead of him, calm.
 */
export async function arrange(page: Page, foes: Foe[], length = 30) {
    await page.evaluate(
        ([foes, length]) => {
            const { main } = (window as unknown as Hooked).hullbreach;
            const game = main.game;
            const ship = game.ship;
            let spot: { x: number; y: number } | null = null;
            for (let y = 1; y < ship.height && !spot; y++)
                for (let x = Math.ceil(length) + 2; x < ship.width; x++) {
                    const [px, py] = [x + 0.5, y + 0.5];
                    const free = [-1, 0, 1].every(
                        (side) =>
                            ship.circleFree(px, py + side, 0.5) &&
                            ship.raycast(px, py + side, 1, -1, 0, 0, 80) >=
                                length,
                    );
                    if (free) {
                        spot = { x: px, y: py };
                        break;
                    }
                }
            if (!spot) throw new Error(`no straight way of ${length} m`);
            const kept = foes.map((foe: Part) => {
                const alien = game.aliens.find(
                    (a: Part) => a.species === foe.species,
                );
                alien.x = spot.x - foe.distance;
                alien.y = spot.y + (foe.across ?? 0);
                alien.angle = 0;
                return alien;
            });
            for (const alien of game.aliens)
                if (!kept.includes(alien)) alien.obj.removeFromParent();
            game.aliens.length = 0;
            game.aliens.push(...kept);
            game.playerX = spot.x;
            game.playerY = spot.y;
            game.yaw = Math.PI;
            game.pitch = 0;
            game.toPlayer = ship.distances(
                Math.floor(spot.x),
                Math.floor(spot.y),
            );
            game.triggerBlocked = false;
            game.updateCamera(0);
            for (const alien of kept) alien.update(0);
        },
        [foes, length] as const,
    );
}

/**
 * Draws a frame and counts the colors in it, the view and the HUD over it
 * scaled down to 96x54: a blank or a broken picture has few.
 */
export function colors(page: Page): Promise<number> {
    return page.evaluate(() => {
        const { main } = (window as unknown as Hooked).hullbreach;
        main.last = performance.now();
        main.frame(main.last);
        const copy = document.createElement("canvas");
        copy.width = 96;
        copy.height = 54;
        const ctx = copy.getContext("2d")!;
        ctx.drawImage(main.renderer.domElement, 0, 0, 96, 54);
        ctx.drawImage(main.hud, 0, 0, 96, 54);
        const { data } = ctx.getImageData(0, 0, 96, 54);
        const seen = new Set<number>();
        for (let i = 0; i < data.length; i += 4)
            seen.add((data[i]! << 16) | (data[i + 1]! << 8) | data[i + 2]!);
        return seen.size;
    });
}

/**
 * The boxes of the chooser's guns on the HUD (960x540), by commando, the
 * beam first, and whether every corner of each is in the camera's view.
 */
export function gunBoxes(page: Page) {
    return page.evaluate(() => {
        const { main, THREE } = (window as unknown as Hooked).hullbreach;
        const camera = main.camera;
        camera.updateMatrixWorld();
        return main.screen.models.map((guns: Part[]) =>
            guns.map((gun) => {
                // the gun's box in its own axes, its corners carried along
                // with it, so a turned gun's box is no bigger than it
                const placed = [
                    gun.position.clone(),
                    gun.quaternion.clone(),
                    gun.scale.clone(),
                ];
                gun.position.set(0, 0, 0);
                gun.quaternion.identity();
                gun.scale.set(1, 1, 1);
                gun.updateMatrixWorld(true);
                const box = new THREE.Box3().setFromObject(gun);
                gun.position.copy(placed[0]);
                gun.quaternion.copy(placed[1]);
                gun.scale.copy(placed[2]);
                gun.updateMatrixWorld(true);
                let [left, top, right, bottom] = [
                    Infinity,
                    Infinity,
                    -Infinity,
                    -Infinity,
                ];
                let inView = true;
                for (let corner = 0; corner < 8; corner++) {
                    const p = new THREE.Vector3(
                        corner & 1 ? box.max.x : box.min.x,
                        corner & 2 ? box.max.y : box.min.y,
                        corner & 4 ? box.max.z : box.min.z,
                    )
                        .applyMatrix4(gun.matrixWorld)
                        .project(camera);
                    if (Math.abs(p.x) > 1 || Math.abs(p.y) > 1 || p.z > 1)
                        inView = false;
                    const x = ((p.x + 1) / 2) * 960;
                    const y = ((1 - p.y) / 2) * 540;
                    left = Math.min(left, x);
                    right = Math.max(right, x);
                    top = Math.min(top, y);
                    bottom = Math.max(bottom, y);
                }
                return { left, top, right, bottom, inView };
            }),
        );
    }) as Promise<
        {
            left: number;
            top: number;
            right: number;
            bottom: number;
            inView: boolean;
        }[][]
    >;
}

/** The chooser's cards on the HUD (960x540), by commando. */
export function cards(page: Page) {
    return page.evaluate(
        () => (window as unknown as Hooked).hullbreach.main.screen.cards,
    ) as Promise<{ x: number; y: number; w: number; h: number }[]>;
}

/**
 * Checks the choice of the commando in the window as it is: each gun whole
 * in view, over its card, the middle of its card's width, above it; then a
 * real click where the second card shows in the window starts a game with
 * the breacher.
 */
export async function checkChoice(page: Page) {
    await chooser(page);
    expect(await colors(page)).toBeGreaterThan(200);
    const shown = await cards(page);
    const boxes = await gunBoxes(page);
    boxes.forEach((guns, i) => {
        const card = shown[i]!;
        for (const gun of guns) {
            expect(gun.inView).toBe(true);
            const middle = (gun.left + gun.right) / 2;
            expect(middle).toBeGreaterThan(card.x);
            expect(middle).toBeLessThan(card.x + card.w);
            expect(gun.bottom).toBeLessThan(card.y + 4);
        }
    });
    const card = shown[1]!;
    const at = await toWindow(page, card.x + card.w / 2, card.y + card.h / 2);
    await page.mouse.click(at.x, at.y);
    await step(page, 1 / 30);
    await shows(page, "Game");
    expect(
        await page.evaluate(
            () => (window as unknown as Hooked).hullbreach.main.game.commandoId,
        ),
    ).toBe(1);
}

/** Kills every alien aboard, as shots would, and runs the game a step. */
export async function clearShip(page: Page) {
    await page.evaluate(() => {
        const game = (window as unknown as Hooked).hullbreach.main.game;
        for (const alien of game.aliens) game.hurtAlien(alien, 1e6);
    });
    await step(page, 1 / 30);
}

/** Presses a key, as the keyboard would, and runs the game a step. */
export async function press(page: Page, key: string) {
    await page.keyboard.press(key);
    await step(page, 1 / 30);
}
