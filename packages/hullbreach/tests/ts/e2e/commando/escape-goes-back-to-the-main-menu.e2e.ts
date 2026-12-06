import { expect, test } from "playwright/test";
import { chooser, type Hooked, open, press, shows } from "../hullbreach";

test("Escape goes back from the choice to the main menu", async ({ page }) => {
    await open(page);
    const children = () =>
        page.evaluate(
            () =>
                (window as unknown as Hooked).hullbreach.main.scene.children
                    .length,
        );
    const before = await children();
    await chooser(page);
    await press(page, "Escape");
    await shows(page, "Menu");
    expect(
        await page.evaluate(
            () => (window as unknown as Hooked).hullbreach.main.game,
        ),
    ).toBeNull();
    // the guns and their light are gone with the choice
    expect(await children()).toBe(before);
});
