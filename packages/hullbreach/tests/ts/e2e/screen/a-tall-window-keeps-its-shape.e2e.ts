import { expect, test } from "playwright/test";
import { checkChoice, open } from "../hullbreach";

// 540x720, a screen held upright: the stage keeps its 16:9 across the
// width, bars above and below, and the choice of the commando works in it
test("a tall window keeps the game's shape", async ({ page }) => {
    await open(page, 540, 720);
    const box = await page.locator("#root > .stage").boundingBox();
    expect(box!.width).toBe(540);
    expect(box!.height).toBe(304);
    expect(box!.y).toBe(Math.round((720 - 304) / 2));
    await checkChoice(page);
});
