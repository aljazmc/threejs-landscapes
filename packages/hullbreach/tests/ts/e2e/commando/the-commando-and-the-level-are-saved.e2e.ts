import { expect, test } from "playwright/test";
import { type Hooked, newGame, open } from "../hullbreach";

// saved, the page left and opened again: Load goes on with the breacher at
// the last level, as he was
test("the commando and the level are kept in the saved game", async ({
    page,
}) => {
    await open(page);
    await newGame(page, 1, 2);
    await page.evaluate(() => {
        const { main } = (window as unknown as Hooked).hullbreach;
        main.game.health = 321;
        main.game.weapon = 1;
        if (!main.save()) throw new Error("not saved");
    });
    await open(page);
    const loaded = await page.evaluate(() => {
        const { main } = (window as unknown as Hooked).hullbreach;
        if (!main.load()) throw new Error("not loaded");
        const g = main.game;
        return {
            commando: g.commandoId,
            level: g.levelIndex,
            health: g.health,
            weapon: g.weapon,
            aliens: g.aliens.length,
            alienHealth: g.aliens[0].health,
        };
    });
    expect(loaded).toEqual({
        commando: 1,
        level: 2,
        health: 321,
        weapon: 1,
        aliens: 10,
        // the stalker, one of the commando's size, at the last level
        alienHealth: 300 * 1.4,
    });
});
