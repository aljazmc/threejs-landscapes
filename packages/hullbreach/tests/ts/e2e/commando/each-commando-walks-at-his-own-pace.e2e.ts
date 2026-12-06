import { expect, test } from "playwright/test";
import { arrange, type Hooked, newGame, open } from "../hullbreach";

// W held for a second along a straight way: the ranger walks 4 m, the
// breacher 3.4 m
test("each commando walks at his own pace", async ({ page }) => {
    await open(page);
    const walked = async (commando: number) => {
        await newGame(page, commando);
        await arrange(page, [{ species: 0, distance: 30 }], 20);
        await page.keyboard.down("KeyW");
        const metres = await page.evaluate(() => {
            const { main } = (window as unknown as Hooked).hullbreach;
            const g = main.game;
            const start = g.playerX;
            for (let i = 0; i < 30; i++) g.movePlayer(1 / 30);
            return start - g.playerX;
        });
        await page.keyboard.up("KeyW");
        return metres;
    };
    expect(await walked(0)).toBeCloseTo(4, 1);
    expect(await walked(1)).toBeCloseTo(3.4, 1);
});
