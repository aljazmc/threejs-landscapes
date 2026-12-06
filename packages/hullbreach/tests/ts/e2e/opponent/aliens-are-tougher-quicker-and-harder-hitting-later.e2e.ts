import { expect, test } from "playwright/test";
import { arrange, type Hooked, newGame, open, step } from "../hullbreach";

// on the last level a stalker starts with 1.4 times the health, walks 1.1
// times as fast and strikes 1.2 times as hard as on the first
test("aliens are tougher, quicker and harder-hitting at the last level", async ({
    page,
}) => {
    await open(page);
    const measure = async (level: number) => {
        await newGame(page, 0, level);
        await arrange(page, [{ species: 0, distance: 4 }]);
        const start = await page.evaluate(() => {
            const g = (window as unknown as Hooked).hullbreach.main.game;
            const a = g.aliens[0];
            const health = a.health;
            g.hurtAlien(a, 1);
            return { health, speed: a.speed(g) };
        });
        // the first blow, quick or heavy, is what it took off
        let blow = 0;
        for (let i = 0; i < 40 && blow === 0; i++) {
            await step(page, 0.25);
            blow = await page.evaluate(
                () =>
                    500 -
                    (window as unknown as Hooked).hullbreach.main.game.health,
            );
        }
        return { ...start, blow };
    };
    const first = await measure(0);
    const last = await measure(2);
    expect(last.health / first.health).toBeCloseTo(1.4);
    expect(last.speed / first.speed).toBeCloseTo(1.1);
    expect(first.blow).toBeGreaterThan(0);
    expect([30, 60]).toContain(first.blow);
    expect([36, 72]).toContain(last.blow);
});
