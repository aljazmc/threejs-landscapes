import { expect, test } from "playwright/test";
import { chooser, type Hooked, open, press, shows } from "../hullbreach";

test("the arrows pick a commando and Enter starts with him", async ({
    page,
}) => {
    await open(page);
    await chooser(page);
    const chosen = () =>
        page.evaluate(
            () => (window as unknown as Hooked).hullbreach.main.screen.chosen,
        );
    expect(await chosen()).toBe(0);
    await press(page, "ArrowRight");
    expect(await chosen()).toBe(1);
    await press(page, "ArrowRight");
    expect(await chosen()).toBe(0);
    await press(page, "ArrowLeft");
    expect(await chosen()).toBe(1);
    await press(page, "Enter");
    await shows(page, "Game");
    expect(
        await page.evaluate(
            () => (window as unknown as Hooked).hullbreach.main.game.commandoId,
        ),
    ).toBe(1);
});
