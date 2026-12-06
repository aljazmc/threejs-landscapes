import { expect, test } from "playwright/test";
import { arrange, type Hooked, newGame, open, type Part } from "../hullbreach";

// a grenade at an alien 8 m ahead: it takes the whole 500 and dies, one
// 3 m behind it takes less, the nearer the more, and one 20 m away nothing
test("a grenade explodes where it hits, the blast fading with the distance", async ({
    page,
}) => {
    await open(page);
    await newGame(page, 0);
    await arrange(page, [
        { species: 0, distance: 8 },
        { species: 6, distance: 11 },
        { species: 8, distance: 28 },
    ]);
    const hurt = await page.evaluate(() => {
        const g = (window as unknown as Hooked).hullbreach.main.game;
        const before = g.aliens.map((a: Part) => a.health);
        g.select(1);
        g.switchTime = 0;
        g.fireGrenade(g.armed);
        // the grenade flies on its own, the aliens standing still meanwhile
        for (let i = 0; i < 120 && g.grenades.length > 0; i++)
            g.updateGrenades(1 / 60);
        return g.aliens.map((a: Part, i: number) => ({
            damage: before[i] - Math.max(0, a.health),
            dead: a.dead,
        }));
    });
    const [target, behind, far] = hurt;
    expect(target!.dead).toBe(true);
    expect(behind!.damage).toBeGreaterThan(0);
    expect(behind!.damage).toBeLessThan(500);
    expect(far!.damage).toBe(0);
});
