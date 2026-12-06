import { expect, test } from "playwright/test";
import { HEIGHT, open, WIDTH } from "../hullbreach";
import { screens } from "./language";

test("every text of every screen fits the view, in every language", async ({
    page,
}) => {
    await open(page);
    for (const language of [0, 1, 2, 3])
        for (const [screen, written] of Object.entries(
            await screens(page, language),
        ))
            for (const { value, x, y, w, h } of written) {
                const where = `${language}, ${screen}: "${value}" at ${x}, ${y}, ${w} x ${h}`;
                expect(x, where).toBeGreaterThanOrEqual(-1);
                expect(y, where).toBeGreaterThanOrEqual(-1);
                expect(x + w, where).toBeLessThanOrEqual(WIDTH + 1);
                expect(y + h, where).toBeLessThanOrEqual(HEIGHT + 1);
            }
});
