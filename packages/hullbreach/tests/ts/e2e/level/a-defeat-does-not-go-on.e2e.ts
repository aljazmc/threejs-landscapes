import { expect, test } from "playwright/test";
import { type Hooked, newGame, open, press, shows, step } from "../hullbreach";

// killed in action on the second level: Enter goes back to the main menu,
// not on to the third
test("a defeat does not go on to the next level", async ({ page }) => {
    await open(page);
    await newGame(page, 0, 1);
    await page.evaluate(() =>
        (window as unknown as Hooked).hullbreach.main.game.hurtPlayer(1e6),
    );
    await step(page, 1 / 30);
    expect(
        await page.evaluate(() => {
            const shown = (window as unknown as Hooked).hullbreach.main.screen;
            return [shown.over, shown.victory];
        }),
    ).toEqual([true, false]);
    await press(page, "Enter");
    await shows(page, "Menu");
});
