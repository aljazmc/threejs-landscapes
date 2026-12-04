import { expect, test } from "playwright/test";
import { PACKAGES } from "../../../playwright.config.ts";
import { type Package, ready } from "../helpers/page.ts";

/**
 * The JavaScript heap of each package stays bounded while it runs: after a
 * garbage collection, it has grown by at most GROWTH from the first frame to
 * SECONDS later, so nothing leaks frame by frame. Only the performance project
 * runs it (PERFORMANCE=1, see playwright.config.ts, or yarn perf).
 */

const SECONDS = 15;
const GROWTH = 16 * 1024 * 1024;

for (const [name, port] of Object.entries(PACKAGES)) {
    test(`${name}: the heap stays bounded`, async ({ page }) => {
        test.setTimeout(180_000);
        const cdp = await page.context().newCDPSession(page);
        const heap = async () => {
            await cdp.send("HeapProfiler.collectGarbage");
            return (await cdp.send("Runtime.getHeapUsage")).usedSize;
        };

        await page.goto(`http://127.0.0.1:${port}/`);
        await ready(page, name as Package);
        const first = await heap();
        await page.waitForTimeout(SECONDS * 1_000);
        const later = await heap();

        expect(
            later - first,
            `${(first / 2 ** 20).toFixed(1)} MB grew to ${(later / 2 ** 20).toFixed(1)} MB`,
        ).toBeLessThan(GROWTH);
    });
}
