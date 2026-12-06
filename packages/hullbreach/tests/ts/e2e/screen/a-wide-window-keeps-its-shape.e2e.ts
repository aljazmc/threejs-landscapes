import { expect, test } from "playwright/test";
import { checkChoice, open } from "../hullbreach";

// 1280x400: the stage keeps its 16:9 in the middle, bars on either side, and
// the choice of the commando works in it as in a window of its own shape
test("a wide window keeps the game's shape", async ({ page }) => {
    await open(page, 1280, 400);
    const box = await page.locator("#root > .stage").boundingBox();
    expect(box!.height).toBe(400);
    expect(box!.width).toBe(711);
    expect(box!.x).toBe(Math.round((1280 - 711) / 2));
    await checkChoice(page);
});
