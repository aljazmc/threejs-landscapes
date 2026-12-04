import { expect, test } from "playwright/test";
import { ready, SCENE } from "../../../../../../tests/e2e/helpers/page.ts";

/**
 * The scene moves by itself, without input: two pictures of the WebGL canvas,
 * taken a while apart, differ.
 */
test("the picture moves", async ({ page }) => {
    await page.goto("/");
    await ready(page, "hullbreach");
    const scene = page.locator(SCENE.hullbreach).first();

    const first = await scene.screenshot();
    await expect
        .poll(async () => !(await scene.screenshot()).equals(first), {
            intervals: [1_000],
            timeout: 30_000,
        })
        .toBe(true);
});
