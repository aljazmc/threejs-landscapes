import { expect, type Page, test } from "playwright/test";
import { type Hooked, open, press } from "../hullbreach";

// the texts a frame of the shown screen writes
function written(page: Page): Promise<string[]> {
    return page.evaluate(() => {
        const { main, Ui } = (window as unknown as Hooked).hullbreach;
        Ui.written.texts = [];
        main.last = performance.now();
        main.frame(main.last);
        const texts = Ui.written.texts.map((t: { value: string }) => t.value);
        Ui.written.texts = null;
        return texts;
    });
}

test("the language chosen in the menu is spoken at once, and after a reload", async ({
    page,
}) => {
    await open(page);
    expect(await written(page)).toContain("Play");
    // Language, the menu's fourth button, then Deutsch, after English
    for (let i = 0; i < 3; i++) await press(page, "ArrowDown");
    await press(page, "Enter");
    await press(page, "ArrowDown");
    await press(page, "Enter");
    const current = () =>
        page.evaluate(
            () => (window as unknown as Hooked).hullbreach.Lang.current,
        );
    expect(await current()).toBe(1);
    expect(await written(page)).toContain("Zurück");
    await open(page);
    expect(await current()).toBe(1);
    expect(await written(page)).toContain("Spielen");
});
