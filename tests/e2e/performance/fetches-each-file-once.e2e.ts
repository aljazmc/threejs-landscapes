import { expect, test } from "playwright/test";
import { PACKAGES } from "../../../playwright.config.ts";
import { type Package, ready } from "../helpers/page.ts";

/**
 * Each package fetches every file once, from the navigation until SECONDS
 * after its first frame: no texture, model or sound is loaded again for each
 * thing that uses it. Only the performance project runs it (PERFORMANCE=1,
 * see playwright.config.ts, or yarn perf).
 */

const SECONDS = 5;

for (const [name, port] of Object.entries(PACKAGES)) {
    test(`${name}: fetches each file once`, async ({ page }) => {
        test.setTimeout(180_000);
        const fetched = new Map<string, number>();
        page.on("request", (request) => {
            const url = request.url();
            if (url.startsWith("data:") || url.startsWith("blob:")) return;
            fetched.set(url, (fetched.get(url) ?? 0) + 1);
        });

        await page.goto(`http://127.0.0.1:${port}/`);
        await ready(page, name as Package);
        await page.waitForTimeout(SECONDS * 1_000);

        const again = [...fetched].filter(([, count]) => count > 1);
        expect(fetched.size).toBeGreaterThan(0);
        expect(again).toEqual([]);
    });
}
