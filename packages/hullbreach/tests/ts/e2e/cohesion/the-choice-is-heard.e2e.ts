import { expect, test } from "playwright/test";
import { chooser, listen, open, played, press, shows } from "../hullbreach";

// moving between the cards blips like the main menu's buttons, and the
// commando chosen racks his gun as the game starts
test("the choice of the commando is heard", async ({ page }) => {
    await open(page);
    await chooser(page);
    await listen(page);
    await press(page, "ArrowRight");
    expect(await played(page)).toEqual(["click"]);
    await press(page, "Enter");
    await shows(page, "Game");
    expect(await played(page)).toEqual(["click", "pick"]);
});
