import { expect, test } from "playwright/test";
import {
    arrange,
    type Hooked,
    listen,
    newGame,
    open,
    type Part,
    played,
} from "../hullbreach";

// the step the grenade bursts in, the explosion is heard and its fireball
// starts; the sound lasts as long as the fireball burns, and longer
test("the explosion is heard as it is seen", async ({ page }) => {
    await open(page);
    await newGame(page, 0);
    await arrange(page, [{ species: 0, distance: 10 }]);
    await listen(page);
    const burst = await page.evaluate(() => {
        const { main, Res } = (window as unknown as Hooked).hullbreach;
        const g = main.game;
        g.select(1);
        g.switchTime = 0;
        g.fireGrenade(g.armed);
        const heard: string[] = (window as unknown as Hooked).hullbreach.played;
        for (let step = 0; step < 120; step++) {
            g.updateGrenades(1 / 60);
            const fires = g.fx.items.filter((it: Part) => it.frames);
            const sounded = heard.includes("explosion");
            if (fires.length > 0 || sounded)
                return {
                    step,
                    fires: fires.length,
                    sounded,
                    burns: fires[0]?.life ?? 0,
                    lasts: Res.sound("explosion").duration,
                };
        }
        return null;
    });
    expect(burst).not.toBeNull();
    expect(burst!.fires).toBe(3);
    expect(burst!.sounded).toBe(true);
    expect(burst!.lasts).toBeGreaterThanOrEqual(burst!.burns);
    // the launch, the explosion, then the alien's death cry (and, for a hit
    // in the head, the headshot's chirp)
    const heard = await played(page);
    expect(heard.slice(0, 2)).toEqual(["launch", "explosion"]);
    expect(heard).toContain("screech");
});
