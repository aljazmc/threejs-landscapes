import { expect, test } from "playwright/test";
import {
    arrange,
    colors,
    type Hooked,
    newGame,
    open,
    type Part,
} from "../hullbreach";

// the fireball's sprites run through the sheet of res/shooter-explosion.png
// frame by frame, the two smaller ones swelling a little later; the fire,
// its sparks and its light are gone within 1.5 s, the smoke rising from it
// within 3.5 s
test("the explosion swells, runs through its frames and fades", async ({
    page,
}) => {
    await open(page);
    await newGame(page, 0);
    await arrange(page, [{ species: 0, distance: 30 }]);
    const calm = await colors(page);
    await page.evaluate(() => {
        const g = (window as unknown as Hooked).hullbreach.main.game;
        g.explode({ x: g.playerX - 6, y: g.playerY, z: 1 }, null);
    });
    const run = (seconds: number) =>
        page.evaluate((seconds) => {
            const g = (window as unknown as Hooked).hullbreach.main.game;
            for (let t = 0; t < seconds - 1e-9; t += 1 / 60)
                g.fx.update(1 / 60);
            const fires = g.fx.items.filter((it: Part) => it.frames);
            return {
                fires: fires.length,
                shown: fires.filter((it: Part) => it.obj.visible).length,
                frames: fires.map((it: Part) => it.frames.indexOf(it.mat.map)),
                lights: g.fx.items.filter((it: Part) => it.light).length,
                items: g.fx.items.length,
            };
        }, seconds);
    const start = await run(1 / 60);
    expect(start.fires).toBe(3);
    // the big fireball at once, the smaller ones a moment later
    expect(start.shown).toBe(1);
    const middle = await run(0.6);
    expect(middle.shown).toBe(3);
    for (const frame of middle.frames) expect(frame).toBeGreaterThan(0);
    expect(await colors(page)).not.toBe(calm);
    const burnt = await run(0.9);
    expect([burnt.fires, burnt.lights]).toEqual([0, 0]);
    expect(burnt.items).toBeLessThanOrEqual(10);
    const end = await run(2);
    expect(end.items).toBe(0);
});
