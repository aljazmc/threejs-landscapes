import { expect, test } from "playwright/test";
import { type Hooked, open } from "../hullbreach";
import { englishOnly, screens, words } from "./language";

test("every screen speaks the chosen language, no English left", async ({
    page,
}) => {
    await open(page);
    const texts = await page.evaluate(
        () => (window as unknown as Hooked).hullbreach.TEXTS,
    );
    for (const language of [1, 2, 3]) {
        const english = englishOnly(texts, language);
        for (const [screen, written] of Object.entries(
            await screens(page, language),
        )) {
            expect(written.length, screen).toBeGreaterThan(0);
            for (const { value } of written) {
                const left = words(value).filter((w) => english.has(w));
                expect(left, `${language}, ${screen}: "${value}"`).toEqual([]);
            }
        }
    }
});
