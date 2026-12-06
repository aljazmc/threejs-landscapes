import { expect, test } from "playwright/test";
import { type Hooked, newGame, open } from "../hullbreach";

// all ten aliens hunting the commando on the last level: a step of the
// game, their minds, paths and animations, takes under 4 ms on average, a
// quarter of a frame at 60 frames a second, drawing aside
test("a step of the fight with every alien hunting is quick", async ({
    page,
}) => {
    await open(page);
    await newGame(page, 0, 2);
    const each = await page.evaluate(() => {
        const { main } = (window as unknown as Hooked).hullbreach;
        const g = main.game;
        g.health = 1e9;
        g.hurtAlien(g.aliens[0], 1);
        for (let i = 0; i < 60; i++) g.update(1 / 60);
        const start = performance.now();
        const steps = 600;
        for (let i = 0; i < steps; i++) {
            g.update(1 / 60);
            main.input.endFrame();
        }
        return (performance.now() - start) / steps;
    });
    console.log(`a step of ten hunting aliens: ${each.toFixed(3)} ms`);
    expect(each).toBeLessThan(4);
});
