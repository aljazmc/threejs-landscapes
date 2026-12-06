import { expect, type Page, test } from "playwright/test";
import { type Hooked, newGame, open, step } from "../hullbreach";

// the texts a frame of the HUD writes, in the language chosen
async function written(page: Page, language: number) {
    return page.evaluate((language) => {
        const { main, Lang } = (window as unknown as Hooked).hullbreach;
        Lang.current = language;
        const texts: string[] = [];
        const t = Lang.t;
        Lang.t = (english: string, args?: unknown[]) => {
            const text = t(english, args);
            texts.push(text);
            return text;
        };
        main.last = performance.now();
        main.frame(main.last);
        Lang.t = t;
        Lang.current = 0;
        return texts;
    }, language);
}

test("the HUD shows the level, in every language", async ({ page }) => {
    await open(page);
    await newGame(page, 0, 2);
    await step(page, 0.1);
    expect(await written(page, 0)).toContain("LEVEL 3/3");
    expect(await written(page, 1)).toContain("STUFE 3/3");
    expect(await written(page, 3)).toContain("STOPNJA 3/3");
});
