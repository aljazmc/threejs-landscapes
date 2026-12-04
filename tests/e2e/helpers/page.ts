import type { Page } from "playwright/test";
import type { PACKAGES } from "../../../playwright.config.ts";

/**
 * What the e2e tests of the packages and the performance tests share: when a
 * package has drawn its first frame, the network cut off, and the frames
 * counted. Not a test itself: Playwright runs only *.e2e.ts.
 */

export type Package = keyof typeof PACKAGES;

/** What shows that a package has drawn its first frame. */
export const READY: Record<Package, string> = {
    // the menu on the HUD, once the resources are loaded
    bloodmoon: "hud",
    hullbreach: "hud",
    moonshadow: "hud",
    // the labels, once both JSON files are loaded and the scene is set up
    ptuj: "#root .labels .label",
    starter: "#root canvas",
};

/** The canvas that WebGL draws the scene of a package on. */
export const SCENE: Record<Package, string> = {
    bloodmoon: "#root > .stage > canvas:not(.hud)",
    hullbreach: "#root > .stage > canvas:not(.hud)",
    moonshadow: "#root > .stage > canvas:not(.hud)",
    ptuj: "#root .stage canvas",
    starter: "#root canvas",
};

/** Waits until the package has drawn its first frame. */
export async function ready(page: Page, name: Package, timeout = 60_000) {
    if (READY[name] !== "hud") {
        await page
            .locator(READY[name])
            .first()
            .waitFor({ state: "attached", timeout });
        return;
    }
    // a game: once the resources are loaded, the menu is drawn on the HUD
    await page.waitForFunction(
        () => {
            const hud = document.querySelector<HTMLCanvasElement>(
                "#root > .stage > canvas.hud",
            );
            const ctx = hud?.getContext("2d");
            if (!hud || !ctx || !hud.width || !hud.height) return false;
            const { data } = ctx.getImageData(0, 0, hud.width, hud.height);
            return data.some((value, i) => i % 4 === 3 && value > 0);
        },
        undefined,
        { timeout },
    );
}

/**
 * Cuts the page off from everything but the dev server, as without a
 * network, and returns the list the refused addresses go into.
 */
export async function offline(page: Page): Promise<string[]> {
    const refused: string[] = [];
    await page.route("**/*", (route) => {
        const url = new URL(route.request().url());
        if (url.hostname === "127.0.0.1" || url.hostname === "localhost") {
            return route.continue();
        }
        refused.push(url.href);
        return route.abort("internetdisconnected");
    });
    return refused;
}

/**
 * Counts the animation frames the page asks for, in window.framesDrawn:
 * three.js and React Three Fiber draw in requestAnimationFrame. Call it before
 * the page loads.
 */
export async function countFrames(page: Page) {
    await page.addInitScript(() => {
        const counted = window as unknown as { framesDrawn: number };
        counted.framesDrawn = 0;
        const request = window.requestAnimationFrame.bind(window);
        window.requestAnimationFrame = (callback) =>
            request((time) => {
                counted.framesDrawn += 1;
                callback(time);
            });
    });
}

/** The frames counted so far, see countFrames(). */
export function framesDrawn(page: Page): Promise<number> {
    return page.evaluate(
        () => (window as unknown as { framesDrawn: number }).framesDrawn,
    );
}

/**
 * A small copy of what the scene canvas of a package shows: its pixels scaled
 * down to 32 × 32, as text, read in an animation frame right after the scene
 * drew it, while WebGL still holds the frame. Cheaper than a screenshot, which
 * takes too long with the software WebGL of a CI runner.
 */
export function picture(page: Page, name: Package): Promise<string> {
    return page.evaluate(
        (selector) =>
            new Promise<string>((resolve, reject) => {
                requestAnimationFrame(() => {
                    const scene =
                        document.querySelector<HTMLCanvasElement>(selector);
                    const copy = document.createElement("canvas");
                    copy.width = copy.height = 32;
                    const ctx = copy.getContext("2d");
                    if (!scene || !ctx) {
                        reject(new Error(`no canvas at ${selector}`));
                        return;
                    }
                    ctx.drawImage(scene, 0, 0, 32, 32);
                    resolve(ctx.getImageData(0, 0, 32, 32).data.join(","));
                });
            }),
        SCENE[name],
    );
}
