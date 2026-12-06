import { expect, test } from "playwright/test";
import { arrange, type Hooked, newGame, open, type Part } from "../hullbreach";

// two aliens in the line of fire: the rail gun's beam goes through both,
// the laser's stops at the first
test("the rail gun pierces every alien in line, the laser stops at the first", async ({
    page,
}) => {
    await open(page);
    const shot = async (commando: number) => {
        await newGame(page, commando);
        await arrange(page, [
            { species: 0, distance: 6 },
            { species: 6, distance: 10 },
        ]);
        return page.evaluate(() => {
            const g = (window as unknown as Hooked).hullbreach.main.game;
            const before = g.aliens.map((a: Part) => a.health);
            g.fireBeam(g.armed);
            return g.aliens.map((a: Part, i: number) => before[i] - a.health);
        });
    };
    const [first, second] = await shot(1);
    expect(first).toBeGreaterThanOrEqual(60);
    expect(second).toBeGreaterThanOrEqual(60);
    const [near, far] = await shot(0);
    expect(near).toBeGreaterThanOrEqual(30);
    expect(far).toBe(0);
});
