import { expect, test } from "playwright/test";
import {
    clearShip,
    type Hooked,
    listen,
    newGame,
    open,
    played,
    press,
    shows,
} from "../hullbreach";

// the third wave cleared: victory, no fanfare for a next level, and Enter
// goes back to the main menu with no game left to resume
test("clearing the last level ends the game", async ({ page }) => {
    await open(page);
    await newGame(page, 0, 2);
    await listen(page);
    await clearShip(page);
    expect(
        await page.evaluate(() => {
            const shown = (window as unknown as Hooked).hullbreach.main.screen;
            return [shown.over, shown.victory];
        }),
    ).toEqual([true, true]);
    expect(await played(page)).not.toContain("levelup");
    await press(page, "Enter");
    await shows(page, "Menu");
    expect(
        await page.evaluate(
            () => (window as unknown as Hooked).hullbreach.main.game,
        ),
    ).toBeNull();
});
