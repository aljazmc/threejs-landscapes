import { expect, test } from "playwright/test";
import { type Hooked, newGame, open, type Part } from "../hullbreach";

// one alien shot: every other one turns hostile and gets its order, the
// small ones and two more rushing at once, the rest lying in wait or
// gathering in packs
test("a hurt alien alerts the whole ship", async ({ page }) => {
    await open(page);
    await newGame(page, 0);
    const roles = await page.evaluate(() => {
        const g = (window as unknown as Hooked).hullbreach.main.game;
        const calm = g.aliens.filter((a: Part) => !a.angry).length;
        g.hurtAlien(g.aliens[0], 30);
        return {
            calm,
            angry: g.aliens.filter((a: Part) => a.angry).length,
            roles: g.aliens.slice(1).map((a: Part) => a.role),
        };
    });
    expect(roles.calm).toBe(10);
    expect(roles.angry).toBe(10);
    const charging = roles.roles.filter((r: string) => r === "charge").length;
    expect(charging).toBeGreaterThanOrEqual(4);
    expect(roles.roles.some((r: string) => r !== "charge")).toBe(true);
});
