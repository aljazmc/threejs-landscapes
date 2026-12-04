import { expect, test } from "playwright/test";
import { picture, ready } from "../../../../../../tests/e2e/helpers/page.ts";

/**
 * The scene moves by itself, without input: two copies of what the WebGL
 * canvas shows, taken a while apart, differ.
 */
test("the picture moves", async ({ page }) => {
    await page.goto("/");
    await ready(page, "starter");

    const first = await picture(page, "starter");
    await expect
        .poll(async () => (await picture(page, "starter")) !== first, {
            intervals: [1_000],
            timeout: 30_000,
        })
        .toBe(true);
});
