import { expect, test } from "playwright/test";
import {
    cards,
    chooser,
    type Hooked,
    open,
    type Part,
    shows,
    step,
    toWindow,
} from "../hullbreach";

test("a click on a card starts a game with its commando", async ({ page }) => {
    await open(page);
    await chooser(page);
    const card = (await cards(page))[1]!;
    const at = await toWindow(page, card.x + card.w / 2, card.y + card.h / 2);
    await page.mouse.click(at.x, at.y);
    await step(page, 1 / 30);
    await shows(page, "Game");
    const game = await page.evaluate(() => {
        const { main, Res } = (window as unknown as Hooked).hullbreach;
        const g = main.game;
        // the gun in hand is a copy of res/shooter-railgun.glb, sharing its mesh
        const mesh = (model: Part) => {
            let found: Part = null;
            model.traverse((o: Part) => {
                found ??= o.isMesh ? o.geometry : null;
            });
            return found;
        };
        return {
            commando: g.commandoId,
            health: g.health,
            speed: g.speed,
            level: g.levelIndex,
            railgun: mesh(g.guns[0]) === mesh(Res.model("railgun")),
        };
    });
    expect(game).toEqual({
        commando: 1,
        health: 650,
        speed: 3.4,
        level: 0,
        railgun: true,
    });
});
