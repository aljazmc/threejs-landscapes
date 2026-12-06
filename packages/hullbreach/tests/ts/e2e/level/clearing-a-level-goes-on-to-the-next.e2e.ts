import { expect, test } from "playwright/test";
import {
    clearShip,
    type Hooked,
    listen,
    newGame,
    open,
    type Part,
    played,
    press,
    shows,
} from "../hullbreach";

// the last alien of the first wave dead: the level's fanfare, and Enter
// boards the second wave, tougher, for the same commando at full health
test("clearing a level goes on to the next", async ({ page }) => {
    await open(page);
    await newGame(page, 1, 0);
    await listen(page);
    await clearShip(page);
    const over = await page.evaluate(() => {
        const g = (window as unknown as Hooked).hullbreach.main.game;
        const shown = (window as unknown as Hooked).hullbreach.main.screen;
        return { over: shown.over, victory: shown.victory, game: g };
    });
    expect(over).toEqual({ over: true, victory: true, game: null });
    expect(await played(page)).toContain("levelup");
    await press(page, "Enter");
    await shows(page, "Game");
    const next = await page.evaluate(() => {
        const g = (window as unknown as Hooked).hullbreach.main.game;
        return {
            commando: g.commandoId,
            level: g.levelIndex,
            health: g.health,
            stalker: g.aliens.find((a: Part) => a.species === 0).health,
            over: g.over,
        };
    });
    expect(next).toEqual({
        commando: 1,
        level: 1,
        health: 650,
        stalker: 300 * 1.2,
        over: false,
    });
});
