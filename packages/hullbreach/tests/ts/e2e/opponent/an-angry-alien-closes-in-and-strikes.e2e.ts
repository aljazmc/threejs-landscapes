import { expect, test } from "playwright/test";
import {
    arrange,
    type Hooked,
    listen,
    newGame,
    open,
    played,
    step,
} from "../hullbreach";

// shot at from 8 m, a stalker comes at the commando through the room and
// claws him: he hears it and his health drops by its blows
test("an angry alien closes in and strikes", async ({ page }) => {
    await open(page);
    await newGame(page, 0);
    await arrange(page, [{ species: 0, distance: 8 }]);
    await listen(page);
    await page.evaluate(() => {
        const g = (window as unknown as Hooked).hullbreach.main.game;
        g.hurtAlien(g.aliens[0], 30);
    });
    const distance = () =>
        page.evaluate(() => {
            const g = (window as unknown as Hooked).hullbreach.main.game;
            return g.distanceTo(g.aliens[0].x, g.aliens[0].y);
        });
    const before = await distance();
    await step(page, 1);
    expect(await distance()).toBeLessThan(before - 2);
    await step(page, 6);
    const health = await page.evaluate(
        () => (window as unknown as Hooked).hullbreach.main.game.health,
    );
    expect(health).toBeLessThan(500);
    // blows of 30 and heavy ones of 60
    expect((500 - health) % 30).toBe(0);
    expect(await played(page)).toContain("hurt");
});
