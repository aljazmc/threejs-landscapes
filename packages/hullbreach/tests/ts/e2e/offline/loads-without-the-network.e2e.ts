import { expect, test } from "playwright/test";
import { offline, ready } from "../../../../../../tests/e2e/helpers/page.ts";

/**
 * The page draws its first frame with nothing but its own server: every
 * request elsewhere is refused, as without a network, and none is made.
 */
test("loads without the network", async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    const refused = await offline(page);

    await page.goto("/");
    await ready(page, "hullbreach");

    expect(refused).toEqual([]);
    expect(errors).toEqual([]);
});
