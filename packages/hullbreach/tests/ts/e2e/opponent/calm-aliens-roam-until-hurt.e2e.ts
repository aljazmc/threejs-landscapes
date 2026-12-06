import { expect, test } from "playwright/test";
import { type Hooked, newGame, open, type Part, step } from "../hullbreach";

// left alone, the boarders wander the ship, each on its own, and leave the
// commando be
test("calm aliens roam the ship until one is hurt", async ({ page }) => {
    await open(page);
    await newGame(page, 0);
    const places = () =>
        page.evaluate(() =>
            (window as unknown as Hooked).hullbreach.main.game.aliens.map(
                (a: Part) => [a.x, a.y],
            ),
        );
    const before = await places();
    await step(page, 8);
    const after = await places();
    const moved = after.filter(
        ([x, y]: number[], i: number) =>
            Math.hypot(x! - before[i]![0]!, y! - before[i]![1]!) > 0.5,
    ).length;
    expect(moved).toBeGreaterThanOrEqual(5);
    expect(
        await page.evaluate(() => {
            const g = (window as unknown as Hooked).hullbreach.main.game;
            return [g.health, g.aliens.some((a: Part) => a.angry)];
        }),
    ).toEqual([500, false]);
});
