import { expect, test } from "playwright/test";
import { type Hooked, open } from "../hullbreach";

// opening the choice of the commando, its guns copied and placed, and a
// new game from it, the ship's aliens built, each take under half a second:
// alone about 15 and 60 ms, but the e2e tests share the software renderer
// of a container, four at a time
test("the choice and a new game open quickly", async ({ page }) => {
    await open(page);
    const times = await page.evaluate(() => {
        const { main } = (window as unknown as Hooked).hullbreach;
        let start = performance.now();
        main.play();
        const choice = performance.now() - start;
        start = performance.now();
        main.newGame(1);
        const game = performance.now() - start;
        return { choice, game };
    });
    console.log(
        `the choice in ${times.choice.toFixed(1)} ms, a game in ${times.game.toFixed(1)} ms`,
    );
    expect(times.choice).toBeLessThan(500);
    expect(times.game).toBeLessThan(500);
});
