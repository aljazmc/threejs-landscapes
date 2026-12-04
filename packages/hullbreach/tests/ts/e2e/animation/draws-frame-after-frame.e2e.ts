import { expect, test } from "playwright/test";
import {
    countFrames,
    framesDrawn,
    ready,
} from "../../../../../../tests/e2e/helpers/page.ts";

/**
 * Once it has drawn its first frame, the page keeps asking for frames: its
 * animation loop runs and doesn't stop. SwiftShader draws slowly, so a few
 * frames in some seconds are enough.
 */
test("draws frame after frame", async ({ page }) => {
    await countFrames(page);
    await page.goto("/");
    await ready(page, "hullbreach");

    const before = await framesDrawn(page);
    await expect
        .poll(() => framesDrawn(page), { timeout: 30_000 })
        .toBeGreaterThanOrEqual(before + 3);
});
