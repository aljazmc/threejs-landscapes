import { expect, test } from "playwright/test";
import {
    chooser,
    type Hooked,
    newGame,
    open,
    press,
    shows,
    step,
} from "../hullbreach";

// six games, each chosen, played a little and left for the menu: the scene
// holds what it held before, the lights are freed, and the JavaScript heap
// grows by less than 16 MB
test("new games do not leak", async ({ page }) => {
    await open(page);
    const cdp = await page.context().newCDPSession(page);
    const measure = async () => {
        await cdp.send("HeapProfiler.collectGarbage");
        const heap = (await cdp.send("Runtime.getHeapUsage")).usedSize;
        const scene = await page.evaluate(() => {
            const { main } = (window as unknown as Hooked).hullbreach;
            let objects = 0;
            main.scene.traverse(() => objects++);
            return { children: main.scene.children.length, objects };
        });
        return { heap, ...scene };
    };
    const round = async (commando: number) => {
        await chooser(page);
        await newGame(page, commando);
        await page.evaluate(() => {
            const g = (window as unknown as Hooked).hullbreach.main.game;
            g.fireBeam(g.armed);
            g.hurtAlien(g.aliens[0], 1);
        });
        await step(page, 2);
        await page.evaluate(() => {
            const { main } = (window as unknown as Hooked).hullbreach;
            main.game.dispose();
            main.game = null;
            main.showMenu();
        });
        await shows(page, "Menu");
    };
    await round(0);
    const before = await measure();
    for (let i = 0; i < 6; i++) await round(i % 2);
    await press(page, "ArrowDown");
    const after = await measure();
    expect(after.children).toBe(before.children);
    expect(after.objects).toBe(before.objects);
    expect(after.heap - before.heap).toBeLessThan(16 * 2 ** 20);
});
