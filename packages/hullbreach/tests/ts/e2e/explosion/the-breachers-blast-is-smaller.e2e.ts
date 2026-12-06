import { expect, test } from "playwright/test";
import { arrange, type Hooked, newGame, open } from "../hullbreach";

// an alien 7.5 m beyond the one hit: inside the ranger's 9 m blast, but out
// of the breacher's lighter grenade's 6.3 m
test("the breacher's blast is smaller than the ranger's", async ({ page }) => {
    await open(page);
    const blast = async (commando: number) => {
        await newGame(page, commando);
        await arrange(page, [
            { species: 0, distance: 8 },
            { species: 6, distance: 15.5 },
        ]);
        return page.evaluate(() => {
            const g = (window as unknown as Hooked).hullbreach.main.game;
            const before = g.aliens[1].health;
            g.explode(
                { x: g.aliens[0].x, y: g.aliens[0].y, z: 1 },
                g.aliens[0],
            );
            return before - g.aliens[1].health;
        });
    };
    expect(await blast(0)).toBeGreaterThan(0);
    expect(await blast(1)).toBe(0);
});
