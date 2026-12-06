import { expect, test } from "playwright/test";
import { colors, open, shows, step, toWindow } from "../hullbreach";

// a window two thirds of 960x540: the whole stage fills it, the title is
// drawn, and Play, clicked where it shows, opens the choice of the commando
test("a small window fits the whole game", async ({ page }) => {
    await open(page, 640, 360);
    const box = await page.locator("#root > .stage").boundingBox();
    expect(box).toEqual({ x: 0, y: 0, width: 640, height: 360 });
    expect(await colors(page)).toBeGreaterThan(200);
    // Play: the first button of the menu, 240x52 at (360, 186)
    const at = await toWindow(page, 480, 212);
    expect(at.x).toBeGreaterThan(0);
    expect(at.y).toBeLessThan(360);
    await page.mouse.click(at.x, at.y);
    await step(page, 1 / 30);
    await shows(page, "CommandoMenu");
});
