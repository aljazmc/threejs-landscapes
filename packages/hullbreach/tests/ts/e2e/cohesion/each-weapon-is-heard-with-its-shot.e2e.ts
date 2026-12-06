import { expect, test } from "playwright/test";
import {
    type Hooked,
    listen,
    newGame,
    open,
    type Part,
    played,
} from "../hullbreach";

// each shot plays its weapon's own sound as its beam or its grenade leaves
// the gun: the laser's zap, the rail gun's charge and crack, the launch
test("each weapon is heard with its own sound as it fires", async ({
    page,
}) => {
    await open(page);
    for (const [commando, sounds] of [
        [0, ["laser", "launch"]],
        [1, ["rail", "launch"]],
    ] as const) {
        await newGame(page, commando);
        await listen(page);
        const seen = await page.evaluate(() => {
            const g = (window as unknown as Hooked).hullbreach.main.game;
            const shots: number[] = [];
            g.fireBeam(g.armed);
            shots.push(g.fx.items.filter((it: Part) => it.beam).length);
            g.select(1);
            g.switchTime = 0;
            g.fireGrenade(g.armed);
            shots.push(g.grenades.length);
            return shots;
        });
        expect(seen).toEqual([1, 1]);
        expect(await played(page)).toEqual([...sounds]);
    }
});
